import json
import os
import shutil
import subprocess
import tempfile
import threading
import uuid
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

APP_DIR = Path(__file__).resolve().parent
JOBS_DIR = Path(os.getenv("JOBS_DIR", "/tmp/video-studio-jobs"))
JOBS_DIR.mkdir(parents=True, exist_ok=True)
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(1024 * 1024 * 1024)))
ALLOWED_ORIGINS = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "*").split(",") if x.strip()]

app = FastAPI(title="Mobil Eğitim Video Stüdyosu API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

_jobs: dict[str, dict[str, Any]] = {}
_lock = threading.Lock()


class HealthResponse(BaseModel):
    status: str
    ffmpeg: bool


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


@app.get("/health", response_model=HealthResponse)
def health():
    return {"status": "ok", "ffmpeg": ffmpeg_available()}


def run_ffmpeg(args: list[str]) -> None:
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args],
        capture_output=True,
        text=True,
        timeout=60 * 60,
    )
    if result.returncode != 0:
        raise RuntimeError((result.stderr or "FFmpeg işlem hatası")[-4000:])


def render_job(job_id: str, job_dir: Path, project: dict[str, Any], media_paths: list[Path], audio_path: Path | None):
    try:
        with _lock:
            _jobs[job_id]["status"] = "processing"
            _jobs[job_id]["message"] = "Sahneler hazırlanıyor"

        scenes = project.get("scenes", [])
        if not isinstance(scenes, list) or not scenes:
            raise ValueError("En az bir sahne eklemelisiniz.")
        if len(scenes) != len(media_paths):
            raise ValueError("Sahne sayısı ile yüklenen medya sayısı eşleşmiyor.")

        fmt = project.get("format", "landscape")
        if fmt == "portrait":
            width, height = 1080, 1920
        elif fmt == "square":
            width, height = 1080, 1080
        else:
            width, height = 1920, 1080
        fps = 25
        clip_paths: list[Path] = []
        srt_entries: list[str] = []
        elapsed = 0.0

        for index, (scene, source) in enumerate(zip(scenes, media_paths)):
            duration = max(1.0, min(float(scene.get("duration", 5)), 600.0))
            caption = str(scene.get("caption", "")).strip()
            output = job_dir / f"scene_{index:04d}.mp4"
            suffix = source.suffix.lower()
            is_video = suffix in {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
            scale = (
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,"
                f"setsar=1,fps={fps},format=yuv420p"
            )
            if is_video:
                args = ["-i", str(source), "-t", str(duration), "-vf", scale,
                        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                        "-r", str(fps), str(output)]
            else:
                args = ["-loop", "1", "-i", str(source), "-t", str(duration),
                        "-vf", scale, "-an", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "23", "-r", str(fps), str(output)]
            run_ffmpeg(args)
            clip_paths.append(output)
            if caption:
                start = elapsed
                end = elapsed + duration
                safe_caption = caption.replace("\\", "\\\\").replace("\n", " ")
                srt_entries.append(
                    f"{len(srt_entries) + 1}\n"
                    f"{_srt_time(start)} --> {_srt_time(end)}\n"
                    f"{safe_caption}\n"
                )
            elapsed += duration
            with _lock:
                _jobs[job_id]["message"] = f"{index + 1}/{len(scenes)} sahne hazırlandı"

        concat_file = job_dir / "concat.txt"
        concat_file.write_text(
            "".join(f"file '{p.as_posix()}'\n" for p in clip_paths),
            encoding="utf-8",
        )
        joined = job_dir / "joined.mp4"
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_file),
                    "-c", "copy", str(joined)])

        final_path = job_dir / "output.mp4"
        if audio_path:
            run_ffmpeg(["-i", str(joined), "-i", str(audio_path),
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", str(final_path)])
        else:
            shutil.copy2(joined, final_path)

        with _lock:
            _jobs[job_id]["status"] = "completed"
            _jobs[job_id]["message"] = "Video hazır"
            _jobs[job_id]["download_url"] = f"/api/jobs/{job_id}/download"
            _jobs[job_id]["size_bytes"] = final_path.stat().st_size
    except Exception as exc:
        with _lock:
            _jobs[job_id]["status"] = "failed"
            _jobs[job_id]["message"] = str(exc)[:1000]


def _srt_time(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, rem = divmod(millis, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{ms:03}"


@app.post("/api/render", status_code=202)
async def create_render_job(
    background_tasks: BackgroundTasks,
    project_json: str = Form(...),
    media_files: list[UploadFile] = File(...),
    audio_file: UploadFile | None = File(default=None),
):
    if not ffmpeg_available():
        raise HTTPException(503, "Sunucuda FFmpeg kurulu değil.")
    try:
        project = json.loads(project_json)
    except json.JSONDecodeError:
        raise HTTPException(400, "project_json geçerli JSON olmalı.")
    if not isinstance(project, dict):
        raise HTTPException(400, "Proje verisi nesne olmalı.")
    if not media_files or len(media_files) > 100:
        raise HTTPException(400, "1-100 arası sahne medyası yükleyin.")

    job_id = uuid.uuid4().hex
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=False)
    media_paths: list[Path] = []
    total_bytes = 0
    try:
        for index, upload in enumerate(media_files):
            suffix = Path(upload.filename or "").suffix.lower()
            if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".m4v", ".webm", ".mkv"}:
                raise HTTPException(415, f"Desteklenmeyen medya türü: {suffix or 'bilinmiyor'}")
            target = job_dir / f"media_{index:04d}{suffix}"
            with target.open("wb") as out:
                while chunk := await upload.read(1024 * 1024):
                    total_bytes += len(chunk)
                    if total_bytes > MAX_UPLOAD_BYTES:
                        raise HTTPException(413, "Toplam yükleme boyutu sınırı aşıldı.")
                    out.write(chunk)
            media_paths.append(target)

        audio_path = None
        if audio_file and audio_file.filename:
            audio_suffix = Path(audio_file.filename).suffix.lower()
            if audio_suffix not in {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}:
                raise HTTPException(415, "Desteklenmeyen ses dosyası.")
            audio_path = job_dir / f"narration{audio_suffix}"
            with audio_path.open("wb") as out:
                while chunk := await audio_file.read(1024 * 1024):
                    total_bytes += len(chunk)
                    if total_bytes > MAX_UPLOAD_BYTES:
                        raise HTTPException(413, "Toplam yükleme boyutu sınırı aşıldı.")
                    out.write(chunk)
    except Exception:
        shutil.rmtree(job_dir, ignore_errors=True)
        raise

    with _lock:
        _jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "message": "İş kuyruğa alındı",
            "download_url": None,
        }
    background_tasks.add_task(render_job, job_id, job_dir, project, media_paths, audio_path)
    return {"job_id": job_id, "status": "queued", "status_url": f"/api/jobs/{job_id}"}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    with _lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(404, "İş bulunamadı.")
        return dict(job)


@app.get("/api/jobs/{job_id}/download")
def download_job(job_id: str):
    with _lock:
        job = _jobs.get(job_id)
    if not job or job.get("status") != "completed":
        raise HTTPException(404, "İndirilecek video henüz hazır değil.")
    output = JOBS_DIR / job_id / "output.mp4"
    if not output.exists():
        raise HTTPException(404, "Video dosyası bulunamadı.")
    return FileResponse(output, media_type="video/mp4", filename="egitim-videosu.mp4")
