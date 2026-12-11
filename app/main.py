"""API routes for the URL shortener."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl

from app import database

app = FastAPI(title="URL Shortener")
app.mount("/static", StaticFiles(directory="static"), name="static")
database.init_db()


class LinkRequest(BaseModel):
    url: HttpUrl  # Pydantic rejects anything that isn't an http/https URL


def add_short_url(link, request):
    link["short_url"] = str(request.base_url) + link["code"]
    return link


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/api/links", status_code=201)
def create_link(body: LinkRequest, request: Request):
    link = database.create_link(str(body.url))
    return add_short_url(link, request)


@app.get("/api/links")
def list_links(request: Request):
    return [add_short_url(link, request) for link in database.get_all_links()]


@app.get("/api/links/{code}")
def get_link(code: str, request: Request):
    link = database.get_link(code)
    if link is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    return add_short_url(link, request)


# This route has to be last, otherwise it would also match paths like /docs.
@app.get("/{code}")
def redirect(code: str):
    link = database.get_link(code)
    if link is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    database.add_click(code)
    # 302 (temporary) so the browser doesn't cache it and every click is counted.
    return RedirectResponse(link["url"], status_code=302)
