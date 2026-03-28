"""
UMT Python Web HW3: aiohttp app on port 3000.
"""
from __future__ import annotations

import errno
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web
from jinja2 import Environment, FileSystemLoader, select_autoescape

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STORAGE_DIR = BASE_DIR / "storage"
DATA_PATH = STORAGE_DIR / "data.json"
TEMPLATES_DIR = BASE_DIR / "templates"

jinja_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def load_messages() -> dict:
    if not DATA_PATH.is_file():
        return {}
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_message_entry(username: str, message: str) -> None:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    key = str(datetime.now())
    data = load_messages()
    data[key] = {"username": username, "message": message}
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


async def index(request: web.Request) -> web.StreamResponse:
    return web.FileResponse(BASE_DIR / "index.html")


async def message_page(request: web.Request) -> web.StreamResponse:
    return web.FileResponse(BASE_DIR / "message.html")


async def message_submit(request: web.Request) -> web.StreamResponse:
    body: bytes = await request.read()
    form_dict = dict(parse_qsl(body.decode("utf-8")))
    username = form_dict.get("username", "")
    message = form_dict.get("message", "")
    save_message_entry(username, message)
    raise web.HTTPFound("/message.html")


async def read_messages(request: web.Request) -> web.StreamResponse:
    data = load_messages()
    items = sorted(data.items(), key=lambda x: x[0], reverse=True)
    template = jinja_env.get_template("read.html")
    html = template.render(messages=items)
    return web.Response(text=html, content_type="text/html", charset="utf-8")


async def serve_style(request: web.Request) -> web.StreamResponse:
    return web.FileResponse(STATIC_DIR / "style.css")


async def serve_logo(request: web.Request) -> web.StreamResponse:
    return web.FileResponse(STATIC_DIR / "logo.png")


@web.middleware
async def not_found_middleware(
    request: web.Request, handler: web.Handler
) -> web.StreamResponse:
    try:
        return await handler(request)
    except web.HTTPNotFound:
        return web.FileResponse(BASE_DIR / "error.html", status=404)


def create_app() -> web.Application:
    app = web.Application(middlewares=[not_found_middleware])
    app.router.add_get("/", index)
    app.router.add_get("/index.html", index)
    app.router.add_get("/message.html", message_page)
    app.router.add_get("/message", message_page)
    app.router.add_post("/message", message_submit)
    app.router.add_get("/read", read_messages)
    app.router.add_get("/style.css", serve_style)
    app.router.add_get("/logo.png", serve_logo)
    return app


def main() -> None:
    try:
        web.run_app(create_app(), host="0.0.0.0", port=3000)
    except OSError as e:
        if e.errno in (errno.EADDRINUSE, 10048):
            raise SystemExit(
                "Порт 3000 зайнятий іншою програмою. Закрийте її або змініть порт у main.py."
            ) from e
        raise


if __name__ == "__main__":
    main()
