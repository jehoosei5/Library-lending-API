from fastapi import FastAPI
from database import create_tables, get_session
from contextlib import asynccontextmanager
from routes.books import app as library_router
from routes.member import app as member_router
from routes.loan import app as loan_router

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

app.include_router(library_router)
app.include_router(member_router)
app.include_router(loan_router)


@app.get("/")
def health():
    return {"message": "Welcome Home"}