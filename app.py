from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from compiler.analyzer import analyze


base_dir = Path(__file__).resolve().parent
static_dir = base_dir / "static"
samples_dir = base_dir / "tests" / "samples"

app = FastAPI(title="RaZa Compiler")


class AnalyzeRequest(BaseModel):
    source: str


@app.get("/api/samples")
def list_samples():
    items = []
    if samples_dir.exists():
        for path in sorted(samples_dir.glob("*.raza")):
            label = path.stem.replace("_", " ")
            items.append(
                {
                    "name": path.name,
                    "label": label,
                    "source": path.read_text(encoding="utf-8"),
                }
            )
    return {"samples": items}


@app.post("/api/analyze")
def run_analysis(req: AnalyzeRequest):
    return analyze(req.source)


# mount static files last so /api routes match first
app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
