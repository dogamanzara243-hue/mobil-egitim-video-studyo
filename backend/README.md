# Video rendering API (prototype)

FastAPI + FFmpeg service for server-side MP4 rendering.

## Endpoints

- GET /health — checks that the API and FFmpeg are available.
- POST /api/render — accepts multipart form fields:
  - project_json: JSON object with format and scenes array
  - media_files: one image/video per scene, in the same order
  - audio_file: optional narration/audio file
- GET /api/jobs/{job_id} — render status
- GET /api/jobs/{job_id}/download — completed MP4

Example project JSON:

{
  "format": "landscape",
  "scenes": [
    {"caption": "Eğitime giriş", "duration": 5},
    {"caption": "İkinci bölüm", "duration": 8}
  ]
}

Supported media: JPG, PNG, WEBP, MP4, MOV, M4V, WEBM, MKV.
Supported audio: MP3, WAV, M4A, AAC, OGG, FLAC.

## Run locally or on a container host

Build and run from the backend directory:

    docker build -t mobil-video-api .
    docker run --rm -p 8000:8000 -v video-jobs:/data/jobs mobil-video-api

Then check:

    http://localhost:8000/health

## Important prototype limitations

- This is an initial rendering prototype, not a production service.
- Job status is held in process memory; restarting the service loses job status.
- There is no user authentication, rate limiting, billing/quota control, persistent database, or automatic job cleanup yet.
- Do not expose this API publicly or connect it to the public website until authentication, quotas, storage limits, and cleanup are implemented.
- A real deployment needs persistent storage and a durable job queue for longer videos.
- Video source audio is currently removed; the optional uploaded narration is used as the final audio track.
- Transitions, background music mixing, pan/zoom, and TTS are not implemented yet.
