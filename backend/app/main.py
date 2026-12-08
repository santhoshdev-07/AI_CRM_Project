from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers.follow_up import router as follow_ups_router
from app.routers.leads import router as leads_router
from app.routers.dashboard import router as dashboard_router
from app.routers.auth import router as auth_router
from app.routers.crm import router as crm_router
from app.config import settings



app = FastAPI(
    title="AI CRM API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_origin,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(leads_router)
app.include_router(follow_ups_router)
app.include_router(dashboard_router)
app.include_router(auth_router)
app.include_router(crm_router)



@app.get("/")
def home():
    return {
        "message": "AI CRM backend is running"
    }


@app.get("/database-health")
def database_health(
    db: Session = Depends(get_db),
):
    result = db.execute(text("SELECT 1"))

    return {
        "status": "Database connected successfully",
        "result": result.scalar(),
    }
