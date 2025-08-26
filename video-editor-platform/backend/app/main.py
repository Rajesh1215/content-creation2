from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import components, process
from app.core.logger import api_logger
import uvicorn

app = FastAPI(title="Video Editor API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    api_logger.info("="*50)
    api_logger.info("🚀 Video Editor API Starting...")
    api_logger.info("📁 Storage directories initialized")
    api_logger.info("✅ Ready to process videos")
    api_logger.info("="*50)

@app.on_event("shutdown")
async def shutdown_event():
    api_logger.info("👋 Shutting down Video Editor API")

@app.get("/")
async def root():
    return {
        "message": "Video Editor API",
        "version": "1.0.0",
        "endpoints": {
            "components": "/api/components",
            "process": "/api/process",
            "available_videos": "/api/process/available-videos"
        }
    }

# Include routers
app.include_router(components.router, prefix="/api/components", tags=["components"])
app.include_router(process.router, prefix="/api/process", tags=["process"])

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)