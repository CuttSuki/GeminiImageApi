# Gemini Image API

A Flask API that sends images to Gemini for analysis. `GET /health` checks Flask, `POST /ping` sends a text-only Gemini probe, and `POST /analyze` accepts raw image bytes and an optional `prompt` query parameter.

## Deploy to Render

1. In the [Render Dashboard](https://dashboard.render.com/), choose **New > Blueprint**, connect GitHub, and select this repository and its `main` branch. Grant Render access to the repository when GitHub prompts you.
2. Enter your Gemini API key in the `GEMINI_API_KEY` secret field and deploy the Blueprint. The included `render.yaml` creates a free Python web service, starts Gunicorn on Render's assigned port, and checks `/health`.
3. Copy the service URL from the Render dashboard after the deployment becomes live.

### Environment variables

| Variable | Value on Render |
| --- | --- |
| `GEMINI_API_KEY` | Required for Gemini requests. Enter the key during Blueprint setup. To rotate it, open the service's **Environment** page and update the value there. |
| `GEMINI_MODEL` | Defaults to `gemini-3.8-flash`. To use another model available to your Gemini API project, update the value in `render.yaml`. |
| `PYTHON_VERSION` | `3.14.10`, set by the Blueprint. |
| `PORT` | Set automatically by Render. Gunicorn uses it at startup. |

Store local credentials in `.env`, which Git ignores. Use Render's environment settings for deployed credentials. [Render Blueprint secrets](https://render.com/docs/blueprint-spec#prompting-for-secret-values)

### Verify the deployment

Replace the sample URL with the one shown in the Render dashboard.

```powershell
$renderUrl = "https://your-service.onrender.com"
curl.exe -i "$renderUrl/health"
curl.exe -i -X POST "$renderUrl/ping"
curl.exe -i -H "Content-Type: application/octet-stream" --data-binary "@image.jpg" "$renderUrl/analyze"
```

`/health` should return `200` with `{"status":"ok"}`. `/ping` should return `200` when Gemini responds with text. If Flask is healthy but `/ping` returns `502` or `504`, check the response and Render logs for the upstream error, then verify the API key and model in the Render environment.

## Run locally on Windows

Use the project's virtual environment. Copy `.env.example` to `.env` if needed, then fill in `GEMINI_API_KEY` before trying `/ping` or `/analyze`.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m flask --app app run --host 127.0.0.1 --port 5000
```

In a second PowerShell terminal, run `ping.py` for a text-only check or `test.py` to pick an image and run the round trip.

```powershell
.\.venv\Scripts\python.exe .\ping.py
.\.venv\Scripts\python.exe .\test.py --prompt "Describe this image."
```
