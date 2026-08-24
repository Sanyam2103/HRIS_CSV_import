from pathlib import Path

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.hris.analyze import analyze
from app.hris.parsing import ParseError

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="HRIS CSV import preview")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "index.html",
        {"result": None, "error": None},
    )


@app.post("/upload", response_class=HTMLResponse)
async def upload(request: Request, file: UploadFile = File(...)) -> HTMLResponse:
    if not file.filename:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"result": None, "error": "Choose a CSV file to upload."},
            status_code=400,
        )

    content = await file.read()
    if not content:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"result": None, "error": "The upload was empty."},
            status_code=400,
        )

    try:
        result = analyze(content)
    except ParseError as exc:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"result": None, "error": str(exc)},
            status_code=400,
        )

    return templates.TemplateResponse(
        request,
        "index.html",
        {"result": result, "error": None},
    )
