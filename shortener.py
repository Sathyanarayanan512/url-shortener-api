import random
import string

from fastapi import FastAPI, HTTPException, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl


class LinkCreate(BaseModel):
    url: HttpUrl

app = FastAPI(title="URL Shortener API")

# In-memory storage: { "abc123": {"url": "https://...", "clicks": 0} }
links: dict[str, dict] = {}


def make_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    while True:
        code = "".join(random.choices(chars, k=length))
        if code not in links:        # avoid collisions
            return code


@app.post("/links", status_code=status.HTTP_201_CREATED)
def create_link(payload: LinkCreate):
    code = make_code()
    links[code] = {"url": str(payload.url), "clicks": 0}
    return {"code": code, "short_url": f"/{code}", "url": str(payload.url)}

@app.get("/{code}")
def redirect(code: str):
    link = links.get(code)
    if link is None:
        raise HTTPException(status_code=404, detail="Unknown code")
    link["clicks"] += 1
    return RedirectResponse(url=link["url"], status_code=307)

@app.get("/links/{code}/stats")
def stats(code: str):
    link = links.get(code)
    if link is None:
        raise HTTPException(status_code=404, detail="Unknown code")
    return {"url": link["url"], "clicks": link["clicks"]}

@app.delete("/links/{code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(code: str):
    if code not in links:
        raise HTTPException(status_code=404, detail="Unknown code")
    del links[code]
    return Response(status_code=status.HTTP_204_NO_CONTENT)