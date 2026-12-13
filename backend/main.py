import json
import os
import shutil
import subprocess
import threading
import uuid
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

JOBS_DIR = Path(os.getenv("JOBS_DIR", "/tmp/video-studio-jobs"))
JOBS_DIR.mkdir(parents=True, exist_ok=True)
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(1024 * 1024 * 1024)))
API_TOKEN = os.getenv("API_TOKEN", "")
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


def _ffmpeg(*args: str) -> None:
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args],
        capture_output=True,
        text=True,
        timeout=60 * 60,
    )
    if result.returncode:
        raise RuntimeError((result.stderr or "FFmpeg işlem hatası")[-3000:])


def _timestamp(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, rest = divmod(millis, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    secs, ms = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{ms:03}"


def _render(job_id: str, folder: Path, project: dict[str, Any], media: list[Path], audio: Path | None):
    try:
        with _lock:
            _jobs[job_id].update(status="processing", message="Sahneler hazırlanıyor")

        scenes = project.get("scenes")
        if not isinstance(scenes, list) or not scenes:
            raise ValueError("En az bir sahne eklemelisiniz.")
        if len(scenes) != len(media):
            raise ValueError("Sahne sayısı ile yüklenen medya sayısı eşleşmiyor.")

        fmt = project.get("format", "landscape")
        resolution = project.get("resolution", "1080p")
        if resolution == "720p":
            width, height = (720, 1280) if fmt == "portrait" else ((720, 720) if fmt == "square" else (1280, 720))
        else:
            width, height = (1080, 1920) if fmt == "portrait" else ((1080, 1080) if fmt == "square" else (1920, 1080))
        fps = "25"
        clips: list[Path] = []
        subtitles: list[str] = []
        elapsed = 0.0

        for i, (scene, source) in enumerate(zip(scenes, media)):
            duration = max(1.0, min(float(scene.get("duration", 5)), 600.0))
            caption = str(scene.get("caption", "")).strip().replace("\n", " ")
            output = folder / f"scene_{i:04d}.mp4"
            is_video = source.suffix.lower() in {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
            vf = (
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,"
                f"setsar=1,fps={fps},format=yuv420p"
            )
            if is_video:
                _ffmpeg("-stream_loop", "-1", "-i", str(source), "-t", str(duration),
                        "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "23", "-r", fps, str(output))
            else:
                _ffmpeg("-loop", "1", "-i", str(source), "-t", str(duration),
                        "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "23", "-r", fps, str(output))
            clips.append(output)

            if caption:
                subtitles.append(
                    f"{len(subtitles) + 1}\n"
                    f"{_timestamp(elapsed)} --> {_timestamp(elapsed + duration)}\n"
                    f"{caption}\n"
                )
            elapsed += duration
            with _lock:
                _jobs[job_id]["message"] = f"{i + 1}/{len(scenes)} sahne hazırlandı"

        concat = folder / "concat.txt"
        concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
        joined = folder / "joined.mp4"
        _ffmpeg("-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(joined))

        video_input = joined
        if subtitles:
            srt = folder / "captions.srt"
            srt.write_text("\n".join(subtitles), encoding="utf-8-sig")
            subtitled = folder / "subtitled.mp4"
            style = "FontName=DejaVu Sans,FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=48"
            _ffmpeg("-i", str(joined), "-vf", f"subtitles={srt}:force_style='{style}'",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    "-an", "-c:a", "aac", str(subtitled))
            video_input = subtitled

        final_path = folder / "output.mp4"
        if audio:
            _ffmpeg("-i", str(video_input), "-i", str(audio), "-map", "0:v:0",
                    "-map", "1:a:0", "-c:v", "copy", "-af", "apad",
                    "-t", str(elapsed), "-c:a", "aac", "-b:a", "192k", str(final_path))
        else:
            shutil.copy2(video_input, final_path)

        with _lock:
            _jobs[job_id].update(
                status="completed",
                message="Video hazır",
                download_url=f"/api/jobs/{job_id}/download",
                size_bytes=final_path.stat().st_size,
            )
    except Exception as exc:
        with _lock:
            _jobs[job_id].update(status="failed", message=str(exc)[:1000])


@app.get("/health")
def health():
    return {"status": "ok", "ffmpeg": shutil.which("ffmpeg") is not None}


@app.post("/api/render", status_code=202)
async def create_render_job(
    background_tasks: BackgroundTasks,
    authorization: str | None = Header(default=None),
    project_json: str = Form(...),
    media_files: list[UploadFile] = File(...),
    audio_file: UploadFile | None = File(default=None),
):
    if not API_TOKEN:
        raise HTTPException(503, "Sunucu API_TOKEN ayarı yapılmamış.")
    if authorization != f"Bearer {API_TOKEN}":
        raise HTTPException(401, "Yetkisiz istek.")
    if not shutil.which("ffmpeg"):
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
    folder = JOBS_DIR / job_id
    folder.mkdir(parents=True, exist_ok=False)
    media_paths: list[Path] = []
    total = 0
    allowed_media = {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".m4v", ".webm", ".mkv"}
    allowed_audio = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
    try:
        for i, upload in enumerate(media_files):
            suffix = Path(upload.filename or "").suffix.lower()
            if suffix not in allowed_media:
                raise HTTPException(415, f"Desteklenmeyen medya türü: {suffix or 'bilinmiyor'}")
            target = folder / f"media_{i:04d}{suffix}"
            with target.open("wb") as stream:
                while chunk := await upload.read(1024 * 1024):
                    total += len(chunk)
                    if total > MAX_UPLOAD_BYTES:
                        raise HTTPException(413, "Toplam yükleme boyutu sınırı aşıldı.")
                    stream.write(chunk)
            media_paths.append(target)

        audio_path = None
        if audio_file and audio_file.filename:
            suffix = Path(audio_file.filename).suffix.lower()
            if suffix not in allowed_audio:
                raise HTTPException(415, "Desteklenmeyen ses dosyası.")
            audio_path = folder / f"narration{suffix}"
            with audio_path.open("wb") as stream:
                while chunk := await audio_file.read(1024 * 1024):
                    total += len(chunk)
                    if total > MAX_UPLOAD_BYTES:
                        raise HTTPException(413, "Toplam yükleme boyutu sınırı aşıldı.")
                    stream.write(chunk)
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise

    with _lock:
        _jobs[job_id] = {"job_id": job_id, "status": "queued", "message": "İş kuyruğa alındı"}
    background_tasks.add_task(_render, job_id, folder, project, media_paths, audio_path)
    return {"job_id": job_id, "status": "queued", "status_url": f"/api/jobs/{job_id}"}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str, authorization: str | None = Header(default=None)):
    if not API_TOKEN or authorization != f"Bearer {API_TOKEN}":
        raise HTTPException(401, "Yetkisiz istek.")
    with _lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(404, "İş bulunamadı.")
        return dict(job)


@app.get("/api/jobs/{job_id}/download")
def download_job(job_id: str, authorization: str | None = Header(default=None)):
    if not API_TOKEN or authorization != f"Bearer {API_TOKEN}":
        raise HTTPException(401, "Yetkisiz istek.")
    with _lock:
        job = _jobs.get(job_id)
    if not job or job.get("status") != "completed":
        raise HTTPException(404, "İndirilecek video henüz hazır değil.")
    output = JOBS_DIR / job_id / "output.mp4"
    if not output.exists():
        raise HTTPException(404, "Video dosyası bulunamadı.")
    return FileResponse(output, media_type="video/mp4", filename="egitim-videosu.mp4")
