"""FastAPI entrypoint for TushN101 personal portfolio and technical blog."""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, Request, Response
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import jinja2
from starlette.background import BackgroundTask
from starlette.concurrency import run_in_threadpool
from starlette.templating import Jinja2Templates

from posts import (
    POSTS,
    TOPICS,
    filter_posts,
    get_adjacent_posts,
    get_post,
    get_topic_counts,
    group_posts_by_year,
)

try:
    from supabase import Client, create_client
except ImportError:
    Client = None
    create_client = None

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

supabase_url = os.environ.get("SUPABASE_URL")
supabase_key = os.environ.get("SUPABASE_KEY")

supabase: Optional[Client] = None
if supabase_url and supabase_key and create_client is not None:
    try:
        supabase = create_client(supabase_url, supabase_key)
    except Exception as e:
        print(f"[Warning] Failed to initialize Supabase client: {e}")

project_slug = "blog"
CONTACT_EMAIL = "tushn4u@gmail.com"


def get_base_url(request: Request) -> str:
    """Determine the canonical base URL, respecting SITE_URL env var or reverse proxy headers."""
    site_url = os.environ.get("SITE_URL")
    if site_url:
        return site_url.rstrip("/")
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    host = request.headers.get(
        "x-forwarded-host", request.headers.get("host", request.url.netloc)
    )
    return f"{proto}://{host}".rstrip("/")


def send_supabase_log(visited_route: str, remote_ip: str, remote_ua: str) -> None:
    """Synchronous worker function to record visitor analytics in Supabase."""
    try:
        if supabase is None:
            return
        _ = supabase.table("logs").insert({
            "visited_proj": project_slug,
            "visited_route": visited_route,
            "remote_ip": remote_ip,
            "remote_ua": remote_ua,
        }).execute()
    except Exception as e:
        print(f"[Error] Failed to send data  {e}")


async def log_visitor_task(visited_route: str, remote_ip: str, remote_ua: str) -> None:
    """Run synchronous Supabase logging in a threadpool without blocking the event loop."""
    await run_in_threadpool(send_supabase_log, visited_route, remote_ip, remote_ua)


def should_track_request(path: str) -> bool:
    """Exclude static assets and crawler files from visitor logs."""
    excluded = ("/favicon.ico", "/robots.txt", "/sitemap.xml")
    if path in excluded or path.endswith(excluded):
        return False
    if "static" in path or path.startswith("/static"):
        return False
    return True


app = FastAPI(title="TushN101")

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@jinja2.pass_context
def custom_url_for(context: dict, name: str, /, **path_params):
    """Bridge Flask-style url_for('static', filename=...) calls to FastAPI/Starlette."""
    request = context.get("request")
    if name == "static" and "filename" in path_params and "path" not in path_params:
        path_params["path"] = path_params.pop("filename")
    if request is not None:
        return request.url_for(name, **path_params)
    return app.url_path_for(name, **path_params)


templates.env.globals["url_for"] = custom_url_for
templates.env.globals["get_base_url"] = get_base_url
templates.env.globals["topics"] = TOPICS


@app.middleware("http")
async def analytics_middleware(request: Request, call_next):
    """Global HTTP middleware for non-blocking visitor analytics via BackgroundTasks."""
    response = await call_next(request)

    try:
        path = request.url.path
        if should_track_request(path):
            remote_ip = (
                request.headers.get("x-real-ip")
                or (
                    request.headers.get("x-forwarded-for", "").split(",")[0].strip()
                    if request.headers.get("x-forwarded-for")
                    else ""
                )
                or (request.client.host if request.client else "")
            )
            remote_ua = request.headers.get("user-agent") or ""

            if response.background is None:
                response.background = BackgroundTasks()
            elif isinstance(response.background, BackgroundTask) and not isinstance(
                response.background, BackgroundTasks
            ):
                existing_task = response.background
                response.background = BackgroundTasks()
                response.background.tasks.append(existing_task)

            response.background.add_task(
                log_visitor_task, path, remote_ip, remote_ua
            )
    except Exception as e:
        print(f"[Error] Failed to schedule analytics task: {e}")

    return response


@app.get("/")
async def index(request: Request, topic: Optional[str] = None):
    if topic and topic in TOPICS:
        return RedirectResponse(url=f"/posts?topic={topic}", status_code=302)

    base_url = get_base_url(request)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "posts": POSTS,
            "total_posts": len(POSTS),
            "topic_counts": get_topic_counts(),
            "base_url": base_url,
            "canonical_url": f"{base_url}/",
            "active_nav": "home",
        },
    )


@app.get("/posts")
async def archive(request: Request, topic: Optional[str] = None):
    base_url = get_base_url(request)
    active_topic = TOPICS.get(topic) if topic else None
    filtered = filter_posts(active_topic.slug if active_topic else None)
    grouped = group_posts_by_year(filtered)
    canonical_url = (
        f"{base_url}/posts?topic={active_topic.slug}"
        if active_topic
        else f"{base_url}/posts"
    )

    return templates.TemplateResponse(
        request=request,
        name="archive.html",
        context={
            "grouped_posts": grouped,
            "total_posts": len(POSTS),
            "filtered_count": len(filtered),
            "active_topic": active_topic,
            "topic_counts": get_topic_counts(),
            "base_url": base_url,
            "canonical_url": canonical_url,
            "active_nav": "posts",
        },
    )


@app.get("/about")
async def about(request: Request):
    base_url = get_base_url(request)
    return templates.TemplateResponse(
        request=request,
        name="about.html",
        context={
            "total_posts": len(POSTS),
            "total_topics": len(TOPICS),
            "base_url": base_url,
            "canonical_url": f"{base_url}/about",
            "active_nav": "about",
        },
    )


@app.get("/contact")
async def contact(request: Request):
    base_url = get_base_url(request)
    return templates.TemplateResponse(
        request=request,
        name="contact.html",
        context={
            "base_url": base_url,
            "canonical_url": f"{base_url}/contact",
            "active_nav": "contact",
            "email_revealed": False,
            "contact_email": "",
        },
    )


@app.post("/contact")
async def contact_reveal(request: Request):
    """Reveal email address on explicit form submission without requiring JavaScript."""
    base_url = get_base_url(request)
    response = templates.TemplateResponse(
        request=request,
        name="contact.html",
        context={
            "base_url": base_url,
            "canonical_url": f"{base_url}/contact",
            "active_nav": "contact",
            "email_revealed": True,
            "contact_email": CONTACT_EMAIL,
        },
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/posts/{id:int}")
async def post_detail(request: Request, id: int):
    post = get_post(id)
    if post is None:
        return HTMLResponse(content="Post not found.", status_code=404)

    base_url = get_base_url(request)
    canonical_url = f"{base_url}/posts/{id}"
    newer_post, older_post = get_adjacent_posts(id)
    topic = TOPICS.get(post.category)

    try:
        return templates.TemplateResponse(
            request=request,
            name=f"posts/post{id}.html",
            context={
                "post": post,
                "topic": topic,
                "newer_post": newer_post,
                "older_post": older_post,
                "base_url": base_url,
                "canonical_url": canonical_url,
                "active_nav": "posts",
            },
        )
    except jinja2.TemplateNotFound:
        return HTMLResponse(content="Post not found.", status_code=404)


@app.get("/robots.txt", include_in_schema=False)
async def robots():
    """Serve static/robots.txt directly from disk."""
    return FileResponse(BASE_DIR / "static" / "robots.txt", media_type="text/plain")


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap():
    """Serve static/sitemap.xml directly from disk."""
    return FileResponse(BASE_DIR / "static" / "sitemap.xml", media_type="application/xml")


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    favicon_path = BASE_DIR / "static" / "favicon.ico"
    if favicon_path.is_file():
        return FileResponse(favicon_path)
    return Response(status_code=204)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
