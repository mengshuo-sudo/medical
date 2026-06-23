from fastapi import APIRouter

from app.api.routes.auth import router as auth_router
from app.api.routes.bill import router as bill_router
from app.api.routes.check import router as check_router
from app.api.routes.doctor import router as doctor_router
from app.api.routes.doctor import schedule_router
from app.api.routes.health import router as health_router
from app.api.routes.log import router as log_router
from app.api.routes.medical import router as medical_router
from app.api.routes.patient import router as patient_router
from app.api.routes.stat import router as stat_router
from app.api.routes.user import router as user_router

api_router = APIRouter(prefix="/api")
api_router.include_router(auth_router)
api_router.include_router(user_router)
api_router.include_router(patient_router)
api_router.include_router(doctor_router)
api_router.include_router(schedule_router)
api_router.include_router(medical_router)
api_router.include_router(check_router)
api_router.include_router(bill_router)
api_router.include_router(stat_router)
api_router.include_router(log_router)
api_router.include_router(health_router)
