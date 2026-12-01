from fastapi import FastAPI
from database import create_tables, get_session
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    """ Lifespan context manager for FastAPI application. """
    create_tables()
    yield
    print("Application shutdown")

app = FastAPI(
    title="Library Lending API",
    description="An API for a Lending Library",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def health():
    return {"message": "Welcome Home"}