from fastapi import FastAPI
from app.api import healthcheck
from app.api.v1.endpoints import agents
from dotenv import load_dotenv
from os import getenv

enviroment = getenv("ENVIRONMENT", "local")
if enviroment == "local":
    load_dotenv(".env.local")
else:
    load_dotenv(".env")

app = FastAPI(
    title="Api to work with agents",
    description="An example of a well-structured FastAPI application.",
    version="1.0.0",
)

app.include_router(healthcheck.router, tags=["Health Check"])
app.include_router(agents.router, prefix="/api/v1", tags=["Agents"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)