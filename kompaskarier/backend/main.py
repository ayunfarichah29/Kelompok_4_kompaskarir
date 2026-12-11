"""Titik masuk REST API KompasKarier. Jalankan: uvicorn main:app --reload --port 8000"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import CONFIG
from database.connection import init_db
from routes import admin_routes, auth_routes, student_routes

app = FastAPI(title=CONFIG["app_name"])
app.add_middleware(CORSMiddleware, allow_origins=CONFIG["cors_origins"], allow_methods=["*"], allow_headers=["*"])
app.include_router(auth_routes.router)
app.include_router(student_routes.router)
app.include_router(admin_routes.router)


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok"}
