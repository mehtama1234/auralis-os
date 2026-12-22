# Deploying Auralis OS Backend to the Cloud

The static Auralis OS Studio is already live on GitHub Pages in **Browser-Standalone mode** at:
`https://mehtama1234.github.io/auralis-speech-platform/publish/studio/`

To upgrade public visitors to **Live API + Real WebSocket Streaming + Local CPU `faster-whisper` ASR**, deploy `services/api-bff/Dockerfile` using any of the 3 options below:

## Option 1: Render (1-Click Blueprint via `render.yaml`)
1. Go to Render Dashboard → **New + → Blueprint** and connect `mehtama1234/auralis-speech-platform`.
2. Render automatically reads `render.yaml` and builds `services/api-bff/Dockerfile`.
3. Verify `https://<your-service>.onrender.com/healthz` returns `{"status":"ok","platform":"Auralis OS"}`.

## Option 2: Fly.io (`fly.toml`)
```sh
fly launch --copy-config --no-deploy
fly deploy
# Optional: enable live CPU faster-whisper ASR
fly deploy --build-arg INSTALL_LIVE_ASR=true -e AURALIS_MODE=live_model
```

## Option 3: Google Cloud Run
```sh
gcloud run deploy auralis-os-api \
  --source . \
  --dockerfile services/api-bff/Dockerfile \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8000
```

## Connect the Static Studio to Your Live Cloud Backend
Rebuild `publish/studio/` pointing `VITE_API_BASE` at your deployed HTTPS URL:
```sh
VITE_API_BASE="https://<your-deployed-api-url>" make publish-studio
git add publish/studio && git commit -m "Point Auralis Studio to live cloud API" && git push
```
