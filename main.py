from fastapi import FastAPI

app = FastAPI(
    title="Library Lending API",
    description="An API for a Lending Library"
)

@app.get("/")
def health():
    return {"message": "Welcome Home"}