from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes import auth_routes, ems_routes

app = FastAPI(title="EMS AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(ems_routes.router)

@app.get("/")
def root():
    return {"message": "EMS backend is running"}
