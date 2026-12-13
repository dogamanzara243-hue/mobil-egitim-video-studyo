# Video rendering API (prototype)

FastAPI + FFmpeg service for server-side MP4 rendering.

## Endpoints

- GET /health — checks that the API and FFmpeg are available.
- POST /api/render — accepts multipart form fields:
  - project_json: JSON object with format, resolution, and scenes array
  - media_files: one image/video per scene, in the same order
  - audio_file: optional narration/audio file
- GET /api/jobs/{job_id} — render status (Bearer token required)
- GET /api/jobs/{job_id}/download — completed MP4 (Bearer token required)

Example project JSON:

{
  "format": "landscape",
  "resolution": "1080p",
  "scenes": [
    {"caption": "Eğitime giriş", "duration": 5},
    {"caption": "İkinci bölüm", "duration": 8}
  ]
}

Supported media: JPG, PNG, WEBP, MP4, MOV, M4V, WEBM, MKV.
Supported audio: MP3, WAV, M4A, AAC, OGG, FLAC.

## Required environment settings

Set these variables in the hosting provider's secret/environment settings. Never commit a real API token to GitHub.

- API_TOKEN: a long, random secret. Required for render, status, and download requests.
- ALLOWED_ORIGINS: set to your exact GitHub Pages origin in production, e.g. https://YOUR-USERNAME.github.io
- MAX_UPLOAD_BYTES: total upload limit (default 1 GiB)
- JOBS_DIR: persistent job storage directory (default /tmp/video-studio-jobs)

An example file is provided as .env.example. Do not use the sample token value.

## Run in a container

From the backend directory:

    docker build -t mobil-video-api .
    docker run --rm -p 8000:8000 -e API_TOKEN='your-long-random-secret' -e ALLOWED_ORIGINS='https://YOUR-USERNAME.github.io' -v video-jobs:/data/jobs mobil-video-api

Then check:

    http://localhost:8000/health

In the mobile web app, enter the deployed API base URL and the same API_TOKEN in the connection section. The token field is not saved with the project draft.

## Important prototype limitations

- This is an initial rendering prototype, not a production service.
- Job status is held in process memory; restarting the service loses job status.
- There is no user account system, per-user quota, rate limiting, durable queue, or automatic cleanup yet.
- Do not expose this API publicly until those production controls are added and tested.
- Use persistent storage and a durable queue for longer videos.
- Uploaded video source audio is removed; the optional uploaded narration is used as the final audio track.
- Transitions, background music mixing, pan/zoom, and TTS are not implemented yet.
- Text-only scenes are not currently rendered; each scene must have an image or video file.
- The 720p/1080p selector is supported for output dimensions.
