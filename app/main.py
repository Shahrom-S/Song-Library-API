from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine
from . import models
from .routers import songs


models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Song Library API",
    description="API for managing songs and their lyrics",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(songs.router)


@app.get("/")
def read_root():
    return {
        "message": "Welcome to Song Library API",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}