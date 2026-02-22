from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.core.config import API_PREFIX, CORS_ORIGINS
from app.core.database import db
from app.services.seeder import seed_words
from app.routers import auth, cards


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.connect()
    db.init_schema()
    seed_words(db.con)
    yield
    db.close()


app = FastAPI(
    title="Dutch Flashcards",
    description="Spaced repetition flashcard app for learning Dutch",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(cards.router, prefix=API_PREFIX)


@app.get(f"{API_PREFIX}/health")
def health():
    return {"status": "ok"}


static_dir = Path(__file__).parent.parent.parent / "frontend" / "dist"
if static_dir.exists():
    # Serve static assets (JS, CSS, images) directly
    app.mount(
        "/assets", StaticFiles(directory=str(static_dir / "assets")), name="assets"
    )

    # SPA catch-all: serve index.html for any non-API route
    @app.get("/{path:path}")
    async def serve_spa(request: Request, path: str):
        # Try to serve the exact file first (e.g. vite.svg, favicon.ico)
        file_path = static_dir / path
        if file_path.is_file():
            return FileResponse(file_path)
        # Otherwise return index.html for client-side routing
        return FileResponse(static_dir / "index.html")
