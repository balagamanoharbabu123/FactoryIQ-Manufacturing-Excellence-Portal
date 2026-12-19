"""Same-origin browser app. Keep the asset list explicit on Windows."""
from pathlib import Path
from starlette.responses import FileResponse, PlainTextResponse
from starlette.routing import Route

UI = Path(__file__).resolve().parents[2] / "frontend"
ASSETS = {"api.js", "Charts.js", "Records.js", "metrics.js", "main.js", "style.css"}
HEADERS = {"Cache-Control": "no-cache", "X-Content-Type-Options": "nosniff"}

async def index(request):
    return FileResponse(UI / "index.html", media_type="text/html", headers=HEADERS)

async def asset(request):
    name = request.path_params["name"]
    if name not in ASSETS:
        return PlainTextResponse("Missing asset", status_code=404)
    mime = "text/css" if name.endswith(".css") else "text/javascript"
    return FileResponse(UI / name, media_type=mime, headers=HEADERS)

def attach_frontend(app):
    app.router.routes.extend([Route("/", index), Route("/ui/{name}", asset)])
