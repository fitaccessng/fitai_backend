from fastapi import APIRouter

from app.api.routes import auth, dashboard, logs, meal_plans, notifications, profiles, wellness, workouts

api_router = APIRouter()
api_router.include_router(auth.router, tags=["auth"])
api_router.include_router(profiles.router, tags=["profile"])
api_router.include_router(meal_plans.router, tags=["meal-plans"])
api_router.include_router(workouts.router, tags=["workouts"])
api_router.include_router(logs.router, tags=["logs"])
api_router.include_router(dashboard.router, tags=["dashboard"])
api_router.include_router(wellness.router, tags=["wellness"])
api_router.include_router(notifications.router, tags=["notifications"])
