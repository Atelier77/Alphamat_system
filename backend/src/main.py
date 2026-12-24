from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.lifespan import lifespan
from src.services.auth.router import router as auth_router
from src.services.forum.router import router as forum_router
from src.services.lessons.router import router as lessons_router
from src.services.achievements.router import router as achievements_router
from src.services.ai_gateway.router import router as ai_router
from src.services.notification.router import router as notification_router

app = FastAPI(
    title="AlphaMat API",
    description="Образовательная платформа и форум по высшей математике",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:80"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "Origin", "X-Requested-With"],
    expose_headers=["Authorization"],
)

app.include_router(auth_router)
app.include_router(forum_router)
app.include_router(lessons_router)
app.include_router(achievements_router)
app.include_router(ai_router)
app.include_router(notification_router)


@app.get("/")
def root():
    return {"message": "AlphaMat API", "status": "healthy"}
