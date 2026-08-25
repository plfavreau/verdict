from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.context import AppContext
from backend.api.routers import flows_router, router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.context = AppContext()
    app.state.context.worker.start()
    yield
    await app.state.context.worker.stop()


app = FastAPI(title="verdict", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
app.include_router(flows_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
