from datetime import datetime
from enum import Enum

from sqlalchemy import JSON, Boolean, DateTime, Enum as SqlEnum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Gender(str, Enum):
    male = "male"
    female = "female"
    other = "other"


class BodyType(str, Enum):
    lean = "lean"
    muscular = "muscular"
    toned = "toned"


class LogType(str, Enum):
    meal = "meal"
    water = "water"
    workout = "workout"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150))
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    profile: Mapped["Profile"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    meal_plans = relationship("MealPlan", back_populates="user", cascade="all, delete-orphan")
    workout_plans = relationship("WorkoutPlan", back_populates="user", cascade="all, delete-orphan")
    logs = relationship("DailyLog", back_populates="user", cascade="all, delete-orphan")
    schedules = relationship("Schedule", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    wellness = relationship("UserWellness", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    weight: Mapped[float | None] = mapped_column(Float, nullable=True)
    height: Mapped[float | None] = mapped_column(Float, nullable=True)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    gender: Mapped[Gender | None] = mapped_column(SqlEnum(Gender), nullable=True)
    target_weight: Mapped[float | None] = mapped_column(Float, nullable=True)
    desired_body_type: Mapped[BodyType | None] = mapped_column(SqlEnum(BodyType), nullable=True)
    has_gym_access: Mapped[bool] = mapped_column(Boolean, default=False)
    daily_workout_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    dietary_habits: Mapped[str | None] = mapped_column(Text, nullable=True)
    bmi: Mapped[float | None] = mapped_column(Float, nullable=True)
    daily_calorie_needs: Mapped[int | None] = mapped_column(Integer, nullable=True)
    projected_goal_weeks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user: Mapped[User] = relationship(back_populates="profile")


class DailyLog(Base):
    __tablename__ = "daily_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    log_type: Mapped[LogType] = mapped_column(SqlEnum(LogType))
    title: Mapped[str] = mapped_column(String(120))
    details: Mapped[str] = mapped_column(Text)
    quantity: Mapped[float | None] = mapped_column(Float, nullable=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    user: Mapped[User] = relationship(back_populates="logs")


class UserWellness(Base):
    __tablename__ = "user_wellness"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True)
    available_foods: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {"morning": [], "afternoon": [], "evening": []},
    )
    generated_meals: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    meal_completion: Mapped[dict] = mapped_column(JSON, default=dict)
    water_intake: Mapped[int] = mapped_column(Integer, default=0)
    macro_target: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {"protein": 140, "carbs": 180, "fat": 55, "calories": 2100},
    )
    workout_queue: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    workout_sessions: Mapped[list] = mapped_column(JSON, default=list)
    streak_days: Mapped[int] = mapped_column(Integer, default=0)
    sleep_hours: Mapped[float] = mapped_column(Float, default=7)
    recovery_notes: Mapped[str] = mapped_column(Text, default="")
    progress_photos: Mapped[list] = mapped_column(JSON, default=list)
    measurements: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {"waist": "", "chest": "", "arm": ""},
    )
    body_scans: Mapped[list] = mapped_column(JSON, default=list)
    weight_entries: Mapped[list] = mapped_column(JSON, default=list)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user: Mapped[User] = relationship(back_populates="wellness")
