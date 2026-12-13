# Video rendering API (prototype)

FastAPI + FFmpeg service for server-side MP4 rendering.

## Free test deployment with Render

The repository includes a root-level render.yaml Blueprint. To deploy:

1. Create a free account at https://render.com/.
2. In the Render dashboard choose **New → Blueprint**.
3. Connect the public GitHub repository:
   https://github.com/dogamanzara243-hue/mobil-egitim-video-studyo
4. Render reads render.yaml and proposes the web service. Review the settings and create the Blueprint.
5. Wait for the first deploy to finish. Open the service URL ending in onrender.com and check /health. It should return status=ok and ffmpeg=true.
6. In the mobile app, enter that service URL in “Render API adresi”.
7. In Render → service → Environment, reveal/copy the generated API_TOKEN value and enter it in the app's password field. Do not share it or commit it to GitHub.

The Blueprint restricts CORS to the GitHub Pages origin, creates a random API_TOKEN, and sets a 512 MiB upload limit for the free test deployment.

## Important free-tier limits

Render's free web service is for testing and hobby use, not production. It spins down after 15 minutes without inbound traffic and takes about a minute to wake. Its local filesystem is ephemeral: uploaded files and rendered MP4s can disappear when the service sleeps, restarts, or redeploys. The free service also has limited CPU/RAM and can be restarted at any time.

Therefore:
- Start by testing a very short project (one or two photos, 10–20 seconds total).
- Keep the browser tab open while rendering and downloading the result immediately.
- Do not rely on it to store finished videos or to render long 10-minute videos reliably.
- Do not upload sensitive or confidential material to this public test service.
- A free service can be unavailable or slow when waking up. This is expected.

Render free plan details: https://render.com/docs/free

## API endpoints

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

- API_TOKEN: a long, random secret. Required for render, status, and download requests.
- ALLOWED_ORIGINS: exact web app origin, e.g. https://dogamanzara243-hue.github.io
- MAX_UPLOAD_BYTES: total upload limit
- JOBS_DIR: job storage directory

Never commit a real API token to GitHub. The .env.example file contains a placeholder only.

## Run in a container

From the backend directory:

    docker build -t mobil-video-api .
    docker run --rm -p 8000:8000 -e API_TOKEN='your-long-random-secret' -e ALLOWED_ORIGINS='https://dogamanzara243-hue.github.io' -v video-jobs:/data/jobs mobil-video-api

Then check:

    http://localhost:8000/health

## Prototype limitations

- Job status is held in process memory; restarting the service loses job status.
- There is no user account system, per-user quota, rate limiting, durable queue, or automatic cleanup.
- The free deployment has no persistent disk. Do not use it as permanent video storage.
- Uploaded source-video audio is removed; optional uploaded narration is used as the final audio track.
- Transitions, background music mixing, pan/zoom, and TTS are not implemented.
- Text-only scenes are not currently rendered; each scene must have an image or video file.
- The 720p/1080p selector controls output dimensions.
