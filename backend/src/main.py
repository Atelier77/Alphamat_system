from fastapi import FastAPI
from src.core.database import engine, Base
from src.lifespan import lifespan

app = FastAPI(title="AlphaMat Backend", version="1.0.0", lifespan=lifespan)


@app.get("/")
def read_root():
    return {"message": "AlphaMat API is running!"}