
from fastapi import FastAPI
from app.api.document_routes import router as document_router
from app.api.chat_routes import router as chat_router

app = FastAPI(
    title="Company AI Assistant",
    description="AI-powered document knowledge assistant",
    version="1.0.0"
)

app.include_router(document_router)
app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "success": True,
        "message": "Company AI Assistant API is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
