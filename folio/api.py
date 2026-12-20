from pathlib import Path
from urllib.parse import unquote

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import engine as e

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.middleware("http")
async def local(request: Request, next_call):
    if request.url.path.startswith("/api/") and request.headers.get("x-folio") != "1":
        return JSONResponse({"detail": "Folio only"}, 403)
    response = await next_call(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"
    )
    return response


@app.exception_handler(ValueError)
async def invalid(request, exc):
    return JSONResponse({"detail": str(exc)}, 422)


@app.get("/api/docs")
def docs():
    with e.db() as c:
        return [
            dict(r)
            for r in c.execute(
                "SELECT docs.id,name,count(*) as n FROM docs JOIN chunks ON docs.id=chunks.doc GROUP BY docs.id ORDER BY name"
            )
        ]


@app.post("/api/demo")
def demo():
    return sum(e.add(k, v.encode()) for k, v in e.DEMO.items())


@app.delete("/api/docs/{key}")
def remove(key: str):
    with e.db() as c:
        return c.execute("DELETE FROM docs WHERE id=?", (key,)).rowcount


@app.post("/api/upload")
async def upload(request: Request):
    data = bytearray()
    async for part in request.stream():
        if len(data) + len(part) > e.LIMIT:
            raise HTTPException(413, "Limit pliku to 2 MB.")
        data.extend(part)
    return await run_in_threadpool(
        e.add, unquote(request.headers.get("x-name", "")), bytes(data)
    )


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    ai: bool = False
    doc: str | None = None


@app.post("/api/ask")
def ask(q: Question):
    if not q.question.strip():
        raise HTTPException(422, "Wpisz pytanie.")
    try:
        return e.ask(q.question, q.ai, q.doc)
    except (httpx.HTTPError, KeyError, TypeError, AttributeError, ValueError) as err:
        raise HTTPException(
            503,
            "Sprawdź Ollamę oraz modele qwen2.5:3b i embeddinggemma. Możesz użyć trybu Wyszukiwanie.",
        ) from err


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))
