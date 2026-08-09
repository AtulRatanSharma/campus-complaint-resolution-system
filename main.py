from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from app.routes import router

app = FastAPI(
    title="Campus Complaint & Resolution API",
    version="1.0.0",
    description="Track campus complaints from reporting to resolution.",
)

app.include_router(router)
app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/app/")
