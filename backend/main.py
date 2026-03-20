from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import material_routes
from backend.routes import auth_routes

app = FastAPI(
    title="MaterialAI API",
    description="AI-based material discovery system backend",
    version="1.0.0"
)

# Configure CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(material_routes.router)
app.include_router(auth_routes.router)

@app.get("/")
async def root():
    return {"message": "Welcome to MaterialAI API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
