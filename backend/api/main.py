import asyncio
import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sse_starlette.sse import EventSourceResponse

from backend.api.schemas import AssessRequest
from backend.config import settings
from backend.data_loader import list_companies
from backend.graph.build_graph import get_app
from backend.baseline.single_agent import run_baseline

app = FastAPI(title="Financial Risk Assessment API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIST = Path(__file__).parent.parent.parent / "frontend" / "dist"


@app.get("/api/companies")
def companies():
    return list_companies()


@app.get("/api/health")
def health():
    return {"status": "ok", "mock_mode": settings.mock_llm}


@app.post("/api/assess")
async def assess(request: AssessRequest):
    return EventSourceResponse(
        _stream_assessment(request.company, request.compare),
        media_type="text/event-stream",
    )


async def _stream_assessment(company: str, compare: bool):
    queue: asyncio.Queue = asyncio.Queue()

    async def emit(event_type: str, data):
        await queue.put({"type": event_type, "data": data})

    initial_state = {
        "company": company,
        "financials": {},
        "quant_findings": {},
        "qualitative_findings": {},
        "evidence_pool": [],
        "debate_history": [],
        "debate_round": 0,
        "max_rounds": settings.max_debate_rounds,
        "converged": False,
        "final_rating": "",
        "rationale": "",
    }
    config = {"configurable": {"emit": emit, "compare": compare}}

    async def run_graph():
        try:
            graph = get_app()
            await graph.ainvoke(initial_state, config)

            if compare:
                baseline = await run_baseline(company)
                await emit("baseline", baseline)
        except Exception as exc:
            await emit("error", {"message": str(exc)})
        finally:
            await queue.put(None)

    task = asyncio.create_task(run_graph())

    while True:
        item = await queue.get()
        if item is None:
            yield {"data": json.dumps({"type": "done"})}
            break
        yield {"data": json.dumps(item)}

    await task


# Serve the React frontend for all non-API routes
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        index = FRONTEND_DIST / "index.html"
        return FileResponse(str(index))
