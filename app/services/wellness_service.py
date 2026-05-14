from __future__ import annotations

import re
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import DailyLog, Profile, User, UserWellness
from app.schemas.wellness import WellnessUpdate

MEAL_WINDOWS = [
    {"key": "morning", "label": "Morning meal", "slot_label": "Morning", "time_range": "6:00 AM - 11:00 AM"},
    {"key": "afternoon", "label": "Afternoon meal", "slot_label": "Afternoon", "time_range": "12:00 PM - 4:00 PM"},
    {"key": "evening", "label": "Evening meal", "slot_label": "Evening", "time_range": "5:00 PM - 9:00 PM"},
]
MACRO_DEFAULTS = {
    "oats": {"calories": 280, "protein": 10, "carbs": 48, "fat": 5},
    "eggs": {"calories": 155, "protein": 13, "carbs": 1, "fat": 11},
    "bread": {"calories": 160, "protein": 5, "carbs": 28, "fat": 2},
    "rice": {"calories": 205, "protein": 4, "carbs": 45, "fat": 0},
    "beans": {"calories": 180, "protein": 12, "carbs": 32, "fat": 1},
    "chicken": {"calories": 220, "protein": 35, "carbs": 0, "fat": 6},
    "beef": {"calories": 250, "protein": 26, "carbs": 0, "fat": 15},
    "fish": {"calories": 200, "protein": 30, "carbs": 0, "fat": 8},
    "pasta": {"calories": 260, "protein": 9, "carbs": 50, "fat": 3},
    "vegetables": {"calories": 80, "protein": 4, "carbs": 14, "fat": 1},
    "fruits": {"calories": 95, "protein": 1, "carbs": 25, "fat": 0},
    "milk": {"calories": 120, "protein": 8, "carbs": 12, "fat": 5},
    "yogurt": {"calories": 140, "protein": 12, "carbs": 8, "fat": 4},
    "potatoes": {"calories": 160, "protein": 4, "carbs": 37, "fat": 0},
    "nuts": {"calories": 180, "protein": 6, "carbs": 6, "fat": 15},
    "avocado": {"calories": 160, "protein": 2, "carbs": 9, "fat": 15},
    "plantain": {"calories": 180, "protein": 2, "carbs": 47, "fat": 0},
    "turkey": {"calories": 190, "protein": 29, "carbs": 0, "fat": 7},
    "salad": {"calories": 70, "protein": 2, "carbs": 9, "fat": 3},
}
DEFAULT_MEASUREMENTS = {"waist": "", "chest": "", "arm": ""}
DEFAULT_NOTIFICATION_PREFERENCES = {
    "push_enabled": False,
    "push_permission": "default",
    "email_enabled": True,
    "achievement_alerts": True,
}
DEFAULT_UI_PREFERENCES = {
    "theme": "emerald",
}
MEAL_BLUEPRINTS = {
    "morning": [["oats", "eggs", "fruits"], ["bread", "eggs", "milk"], ["yogurt", "fruits", "nuts"], ["plantain", "eggs", "avocado"]],
    "afternoon": [["rice", "chicken", "vegetables"], ["beans", "fish", "vegetables"], ["pasta", "turkey", "salad"], ["potatoes", "beef", "vegetables"]],
    "evening": [["fish", "vegetables", "potatoes"], ["chicken", "salad", "avocado"], ["beans", "vegetables", "plantain"], ["turkey", "vegetables", "rice"]],
}
EXERCISE_LIBRARY = {
    "beginner": {
        "warm_up": ["Neck rotations", "Arm circles", "Slow marching", "Light jumping jacks"],
        "activation": ["Bodyweight squats", "Knee push-ups", "Slow mountain climbers"],
        "moderate": {
            "upper": ["Incline push-ups", "Resistance band row", "Shoulder taps", "Dead bug"],
            "lower": ["Bodyweight squats", "Step-ups", "Glute bridges", "Reverse lunges"],
            "full": ["Standard squats", "Knee push-ups", "Plank", "Lunges"],
        },
        "high": ["High knees", "Fast mountain climbers", "Low-impact burpees"],
        "cooldown": ["Hamstring stretch", "Quad stretch", "Deep breathing", "Slow walking"],
    },
    "intermediate": {
        "warm_up": ["World's greatest stretch", "Arm swings", "Jog in place", "Jumping jacks"],
        "activation": ["Goblet squats", "Push-ups", "Bear plank shoulder taps"],
        "moderate": {
            "upper": ["Bench press", "Seated row", "Arnold press", "Plank drag"],
            "lower": ["Goblet squats", "Romanian deadlift", "Walking lunges", "Hip thrusts"],
            "full": ["Standard squats", "Push-ups", "Plank", "Alternating lunges"],
        },
        "high": ["Burpees", "Fast mountain climbers", "High knees"],
        "cooldown": ["Hip flexor stretch", "Chest opener", "Deep breathing", "Easy walk"],
    },
    "advanced": {
        "warm_up": ["Dynamic inchworms", "Lateral lunges", "Jump rope", "Skater hops"],
        "activation": ["Tempo squats", "Plyo push-ups", "Sprinter mountain climbers"],
        "moderate": {
            "upper": ["Bench press", "Pull-ups", "Overhead press", "Renegade rows"],
            "lower": ["Barbell squat", "Deadlift", "Bulgarian split squat", "Hip thrust"],
            "full": ["Thrusters", "Push-ups", "Walking lunges", "Hollow hold"],
        },
        "high": ["Burpees", "Jump squats", "Box jumps"],
        "cooldown": ["Pigeon stretch", "Spinal twist", "Breathing reset", "Slow walk"],
    },
}

LEVEL_CONFIG = {
    "beginner": {
        "warm_up_work": 30,
        "warm_up_rest": 20,
        "activation_work": 30,
        "activation_rest": 20,
        "moderate_work": 35,
        "moderate_rest": 20,
        "high_work": 40,
        "high_rest": 15,
        "cooldown_work": 30,
        "cooldown_rest": 10,
        "exercise_modifier": "safer progressions, longer prep, and lower joint stress",
    },
    "intermediate": {
        "warm_up_work": 30,
        "warm_up_rest": 15,
        "activation_work": 35,
        "activation_rest": 15,
        "moderate_work": 40,
        "moderate_rest": 15,
        "high_work": 45,
        "high_rest": 10,
        "cooldown_work": 30,
        "cooldown_rest": 10,
        "exercise_modifier": "balanced pacing with moderate rest windows",
    },
    "advanced": {
        "warm_up_work": 35,
        "warm_up_rest": 10,
        "activation_work": 40,
        "activation_rest": 10,
        "moderate_work": 45,
        "moderate_rest": 10,
        "high_work": 50,
        "high_rest": 10,
        "cooldown_work": 30,
        "cooldown_rest": 10,
        "exercise_modifier": "higher intensity, complex movements, and shorter rest",
    },
}


async def get_or_create_wellness(db: AsyncSession, user: User) -> UserWellness:
    wellness = await db.scalar(select(UserWellness).where(UserWellness.user_id == user.id))
    if wellness:
        return wellness

    wellness = UserWellness(user_id=user.id)
    db.add(wellness)
    await db.commit()
    await db.refresh(wellness)
    return wellness


async def fetch_logs(db: AsyncSession, user_id: int) -> list[DailyLog]:
    result = await db.scalars(select(DailyLog).where(DailyLog.user_id == user_id).order_by(DailyLog.logged_at.desc()))
    return list(result.all())


async def update_wellness(db: AsyncSession, user: User, payload: WellnessUpdate) -> UserWellness:
    wellness = await get_or_create_wellness(db, user)
    updates = payload.model_dump(exclude_unset=True)
    fitness_level = updates.pop("fitness_level", None)
    notification_preferences = updates.pop("notification_preferences", None)
    ui_preferences = updates.pop("ui_preferences", None)
    if fitness_level:
        wellness.measurements = {
            **merge_measurement_meta(wellness.measurements),
            "fitness_level": fitness_level,
        }
    if notification_preferences is not None:
        wellness.measurements = {
            **merge_measurement_meta(wellness.measurements),
            "_notification_preferences": {
                **resolve_notification_preferences(wellness),
                **notification_preferences,
            },
        }
    if ui_preferences is not None:
        wellness.measurements = {
            **merge_measurement_meta(wellness.measurements),
            "_ui_preferences": {
                **resolve_ui_preferences(wellness),
                **ui_preferences,
            },
        }
    for key, value in updates.items():
        setattr(wellness, key, value)
    db.add(wellness)
    await db.commit()
    await db.refresh(wellness)
    return wellness


async def generate_daily_meals(db: AsyncSession, user: User) -> UserWellness:
    wellness = await get_or_create_wellness(db, user)
    wellness.generated_meals = build_daily_meals(wellness.available_foods or {}, user.profile)
    db.add(wellness)
    await db.commit()
    await db.refresh(wellness)
    return wellness


async def generate_workout_queue(db: AsyncSession, user: User) -> UserWellness:
    wellness = await get_or_create_wellness(db, user)
    minutes = user.profile.daily_workout_minutes or 30
    session_count = len(wellness.workout_sessions or [])
    wellness.workout_queue = build_workout_queue(user.profile, minutes, wellness, session_count)
    db.add(wellness)
    await db.commit()
    await db.refresh(wellness)
    return wellness


def serialize_wellness(wellness: UserWellness, logs: list[DailyLog], profile: Profile) -> dict:
    analytics = build_analytics(logs, profile, wellness)
    return {
        "id": wellness.id,
        "available_foods": wellness.available_foods or {"morning": [], "afternoon": [], "evening": []},
        "fitness_level": resolve_fitness_level(profile, wellness),
        "generated_meals": wellness.generated_meals,
        "meal_completion": wellness.meal_completion or {},
        "water_intake": wellness.water_intake or 0,
        "macro_target": wellness.macro_target or {"protein": 140, "carbs": 180, "fat": 55, "calories": 2100},
        "workout_queue": wellness.workout_queue,
        "workout_sessions": wellness.workout_sessions or [],
        "streak_days": wellness.streak_days or 0,
        "sleep_hours": wellness.sleep_hours or 0,
        "recovery_notes": wellness.recovery_notes or "",
        "progress_photos": wellness.progress_photos or [],
        "measurements": normalize_measurements(wellness.measurements),
        "body_scans": wellness.body_scans or [],
        "weight_entries": wellness.weight_entries or [],
        "notification_preferences": resolve_notification_preferences(wellness),
        "ui_preferences": resolve_ui_preferences(wellness),
        "updated_at": wellness.updated_at,
        "analytics": analytics,
    }


def build_daily_meals(available_foods: dict, profile: Profile) -> dict:
    today = datetime.utcnow().strftime("%A")
    goal = determine_goal(profile)
    meals = []
    for window in MEAL_WINDOWS:
        chosen_foods = normalise_food_list(available_foods.get(window["key"], []))
        blueprints = MEAL_BLUEPRINTS[window["key"]]
        picked_blueprint = next(
            (group for group in blueprints if all(food in chosen_foods for food in group)),
            next((group for group in blueprints if any(food in chosen_foods for food in group)), blueprints[0]),
        )
        final_items = [food for food in picked_blueprint if food in chosen_foods] or picked_blueprint
        macro = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}
        for food in final_items:
            unit = MACRO_DEFAULTS.get(food, {"calories": 120, "protein": 6, "carbs": 12, "fat": 4})
            for field in macro:
                macro[field] += unit[field]
        meals.append(
            {
                "key": window["key"],
                "title": build_meal_title(window["slot_label"], goal),
                "label": window["label"],
                "day": today,
                "timeRange": window["time_range"],
                "items": final_items,
                "macro": macro,
                "guidance": build_meal_guidance(goal),
                "completed": False,
            }
        )

    return {"day": today, "generatedAt": datetime.utcnow().isoformat(), "meals": meals}


def build_workout_queue(profile: Profile, duration_minutes: int, wellness: UserWellness, session_count: int) -> dict:
    fitness_level = resolve_fitness_level(profile, wellness)
    level_config = LEVEL_CONFIG[fitness_level]
    split_order = ["upper", "lower", "full"]
    day_index = datetime.utcnow().weekday()
    focus = "lower" if day_index % 3 == 1 else split_order[day_index % len(split_order)]
    focus_label = "Leg day" if focus == "lower" else "Upper body" if focus == "upper" else "Conditioning"
    age_modifier = "lower-impact recovery bias" if (profile.age or 0) >= 45 else "standard recovery"
    goal_modifier = determine_goal(profile)
    exercise_blueprint = EXERCISE_LIBRARY[fitness_level]
    high_stage = pick_high_intensity_block(exercise_blueprint["high"], profile, fitness_level)
    moderate_stage = pick_moderate_block(exercise_blueprint["moderate"][focus], profile, fitness_level)
    stages = [
        ("warm_up", "Warm-up", exercise_blueprint["warm_up"][:select_count(duration_minutes, 3)]),
        ("activation", "Light activation", exercise_blueprint["activation"][:select_count(duration_minutes, 3)]),
        ("moderate", "Moderate intensity", moderate_stage[:select_count(duration_minutes, 4)]),
        ("high", "High intensity", high_stage[:select_count(duration_minutes, 3)]),
        ("cooldown", "Cooldown / stretch", exercise_blueprint["cooldown"][:select_count(duration_minutes, 3)]),
    ]
    exercises = []
    stage_payload = []
    for stage_index, (stage_key, stage_label, stage_exercises) in enumerate(stages):
        stage_items = []
        for exercise_index, exercise in enumerate(stage_exercises):
            exercise_item = build_progressive_exercise(
                exercise=exercise,
                focus=focus,
                stage_key=stage_key,
                stage_label=stage_label,
                fitness_level=fitness_level,
                level_config=level_config,
                gym_access=profile.has_gym_access,
                progression_week=get_progression_week(session_count),
                running_index=len(exercises),
            )
            exercises.append(exercise_item)
            stage_items.append(exercise_item)
        stage_payload.append(
            {
                "key": stage_key,
                "label": stage_label,
                "order": stage_index + 1,
                "description": build_stage_description(stage_key, fitness_level),
                "items": stage_items,
            }
        )
    return {
        "focus": focus,
        "focusLabel": focus_label,
        "fitnessLevel": fitness_level,
        "note": f"{'Gym' if profile.has_gym_access else 'Home'} session with progressive intensity, tuned for {fitness_level} level, {goal_modifier.replace('_', ' ')}, and {age_modifier}.",
        "stages": stage_payload,
        "progressionWeek": get_progression_week(session_count),
        "timerGuide": {
            "warm_up": f"{level_config['warm_up_work']} sec work / {level_config['warm_up_rest']} sec rest",
            "high": f"{level_config['high_work']} sec work / {level_config['high_rest']} sec rest",
        },
        "exercises": exercises,
    }


def build_analytics(logs: list[DailyLog], profile: Profile, wellness: UserWellness) -> dict:
    weight_series = wellness.weight_entries or build_fallback_weights(profile.weight, profile.target_weight)
    completed_workouts = len([session for session in (wellness.workout_sessions or []) if session.get("completedAt")])
    skipped_workouts = len([session for session in (wellness.workout_sessions or []) if session.get("skippedAt") or session.get("type") == "skip"])
    meal_completion = wellness.meal_completion or {}
    today_key = datetime.utcnow().date().isoformat()
    completed_meals = len([value for value in (meal_completion.get(today_key) or {}).values() if value])
    consistency_score = min(100, round(completed_workouts * 12 + completed_meals * 6 + min(wellness.water_intake or 0, 8) * 2))
    goal_prediction = estimate_goal_weeks(weight_series, profile.target_weight)
    plateau = detect_plateau(weight_series)
    achievements = [
        {"label": "25% completed", "unlocked": consistency_score >= 25},
        {"label": "First 5kg lost", "unlocked": calculate_weight_lost(weight_series) >= 5},
        {"label": "First 30-day streak", "unlocked": (wellness.streak_days or 0) >= 30},
    ]
    timeline = [
        {"label": "Logged sessions", "value": len(logs) + len(wellness.workout_sessions or [])},
        {"label": "Progress photos", "value": len(wellness.progress_photos or [])},
        {"label": "Body scans", "value": len(wellness.body_scans or [])},
        {"label": "Current streak", "value": wellness.streak_days or 0},
    ]
    return {
        "weightSeries": weight_series,
        "plateau": plateau,
        "consistencyScore": consistency_score,
        "goalPrediction": goal_prediction,
        "weeklySummary": f"At your current consistency, you may reach your target in {goal_prediction} weeks.",
        "missedWorkoutAlert": f"You skipped {skipped_workouts} workouts this week." if skipped_workouts >= 2 else "You are staying close to plan.",
        "timeline": timeline,
        "achievements": achievements,
    }


def normalise_food_list(items: list[str]) -> list[str]:
    seen: list[str] = []
    for item in items:
        candidate = item.strip().lower()
        if candidate and candidate not in seen:
            seen.append(candidate)
    return seen


def determine_goal(profile: Profile) -> str:
    if profile.target_weight and profile.weight:
        if profile.target_weight > profile.weight:
            return "gain"
        if profile.target_weight < profile.weight:
            return "lose"
    return "maintain"


def build_meal_title(slot_label: str, goal: str) -> str:
    if goal == "gain":
        return f"{slot_label} fuel"
    if goal == "lose":
        return f"{slot_label} lean plate"
    return f"{slot_label} balance plate"


def build_meal_guidance(goal: str) -> str:
    if goal == "gain":
        return "Push protein and carbs a little higher to support training."
    if goal == "lose":
        return "Keep the plate high-volume and protein-forward."
    return "Aim for a steady plate you can repeat consistently."


def build_exercise_example(exercise: str, gym_access: bool) -> str:
    equipment_line = (
        "Control the lowering phase and use clean form."
        if gym_access
        else "Use bodyweight or a backpack/band if you need resistance."
    )
    return f"{exercise}: keep your chest proud, brace your core, and move through a full range. {equipment_line}"


def resolve_fitness_level(profile: Profile, wellness: UserWellness | None = None) -> str:
    measurements = normalize_measurements(wellness.measurements if wellness else None)
    if measurements.get("fitness_level") in LEVEL_CONFIG:
        return measurements["fitness_level"]
    habits = profile.dietary_habits or ""
    match = re.search(r"Fitness level:\s*(beginner|intermediate|advanced)", habits, re.IGNORECASE)
    if match:
        return match.group(1).lower()
    return "beginner"


def normalize_measurements(measurements: dict | None) -> dict:
    source = measurements or {}
    return {
        "waist": source.get("waist", ""),
        "chest": source.get("chest", ""),
        "arm": source.get("arm", ""),
        **({"fitness_level": source["fitness_level"]} if source.get("fitness_level") else {}),
    }


def merge_measurement_meta(measurements: dict | None) -> dict:
    source = measurements or {}
    merged = normalize_measurements(source)
    if source.get("_notification_preferences") is not None:
        merged["_notification_preferences"] = source["_notification_preferences"]
    if source.get("_ui_preferences") is not None:
        merged["_ui_preferences"] = source["_ui_preferences"]
    return merged


def resolve_notification_preferences(wellness: UserWellness | None) -> dict:
    source = wellness.measurements if wellness and wellness.measurements else {}
    prefs = source.get("_notification_preferences") or {}
    return {
        **DEFAULT_NOTIFICATION_PREFERENCES,
        **prefs,
    }


def resolve_ui_preferences(wellness: UserWellness | None) -> dict:
    source = wellness.measurements if wellness and wellness.measurements else {}
    prefs = source.get("_ui_preferences") or {}
    return {
        **DEFAULT_UI_PREFERENCES,
        **prefs,
    }


def select_count(duration_minutes: int, default_count: int) -> int:
    if duration_minutes <= 20:
        return max(2, default_count - 1)
    if duration_minutes >= 45:
        return default_count
    return default_count


def get_progression_week(session_count: int) -> int:
    return max(1, min(6, session_count + 1))


def build_stage_description(stage_key: str, fitness_level: str) -> str:
    descriptions = {
        "warm_up": "Prepare joints, breathing, and movement quality before load increases.",
        "activation": "Wake up the target muscles and raise the heart rate gradually.",
        "moderate": "Main training block with solid work capacity and controlled form.",
        "high": "Shortest but hardest block, adjusted to fitness level and recovery needs.",
        "cooldown": "Lower the heart rate, stretch, and reduce injury risk.",
    }
    return f"{descriptions[stage_key]} Adapted for {fitness_level} level."


def build_progressive_exercise(
    *,
    exercise: str,
    focus: str,
    stage_key: str,
    stage_label: str,
    fitness_level: str,
    level_config: dict,
    gym_access: bool,
    progression_week: int,
    running_index: int,
) -> dict:
    work_key = f"{stage_key}_work"
    rest_key = f"{stage_key}_rest"
    duration_seconds = level_config[work_key]
    rest_seconds = level_config[rest_key]
    reps = {
        "warm_up": "easy pace",
        "activation": "controlled reps",
        "moderate": "8-12 reps" if focus != "full" else "40 sec",
        "high": "fast pace",
        "cooldown": "slow breathing",
    }[stage_key]
    sets = 1 if stage_key in {"warm_up", "cooldown"} else 2 if fitness_level == "beginner" else 3
    return {
        "id": f"{stage_key}-{running_index}-{exercise}".lower().replace(" ", "-"),
        "exercise_name": exercise,
        "duration_seconds": duration_seconds,
        "rest_seconds": rest_seconds,
        "sets": sets,
        "reps": reps,
        "stage": stage_key,
        "stage_label": stage_label,
        "intensity": stage_key,
        "example": build_exercise_example(exercise, gym_access),
        "difficulty_progression": build_difficulty_progression(exercise, progression_week),
        "skipped": False,
        "completed": False,
    }


def pick_high_intensity_block(base_block: list[str], profile: Profile, fitness_level: str) -> list[str]:
    if (profile.weight or 0) >= 95 or (profile.age or 0) >= 45:
        return ["Fast marching", "Shadow boxing", "Step jacks"] if fitness_level == "beginner" else ["Power step-ups", "Battle ropes", "Fast marches"]
    return base_block


def pick_moderate_block(base_block: list[str], profile: Profile, fitness_level: str) -> list[str]:
    if not profile.has_gym_access:
        swap_map = {
            "Bench press": "Push-ups",
            "Seated row": "Resistance band row",
            "Arnold press": "Pike push-ups",
            "Barbell squat": "Bodyweight squats",
            "Deadlift": "Hip hinge good mornings",
            "Pull-ups": "Resistance band pulls",
        }
        return [swap_map.get(item, item) for item in base_block]
    return base_block


def build_difficulty_progression(exercise: str, progression_week: int) -> dict:
    progressions = {
        "Knee push-ups": {"week_1": "Knee push-ups", "week_3": "Standard push-ups", "week_6": "Decline push-ups"},
        "Incline push-ups": {"week_1": "Incline push-ups", "week_3": "Standard push-ups", "week_6": "Feet-elevated push-ups"},
        "Bodyweight squats": {"week_1": "Bodyweight squats", "week_3": "Tempo squats", "week_6": "Jump squats"},
        "Goblet squats": {"week_1": "Goblet squats", "week_3": "Front squats", "week_6": "Paused front squats"},
        "Slow mountain climbers": {"week_1": "Slow mountain climbers", "week_3": "Standard mountain climbers", "week_6": "Fast mountain climbers"},
    }
    default = {"week_1": exercise, "week_3": f"{exercise} with more control", "week_6": f"{exercise} with higher intensity"}
    progression = progressions.get(exercise, default)
    progression["current_week"] = progression_week
    return progression


def build_fallback_weights(current_weight: float | None, target_weight: float | None) -> list[dict]:
    start = current_weight or 80
    target = target_weight if target_weight is not None else start - 5
    delta = (target - start) / 5
    return [{"label": f"W{index + 1}", "value": round(start + delta * index, 1)} for index in range(6)]


def estimate_goal_weeks(weight_series: list[dict], target_weight: float | None) -> int:
    if not target_weight or not weight_series:
        return 0
    current = weight_series[-1]["value"]
    previous = weight_series[-3]["value"] if len(weight_series) >= 3 else weight_series[0]["value"]
    if current == target_weight:
        return 0
    pace = max(abs((current - previous) / 3), 0.2)
    return max(1, int(abs(current - target_weight) / pace + 0.999))


def detect_plateau(weight_series: list[dict]) -> str:
    if len(weight_series) < 3:
        return "Not enough data yet."
    last_three = [entry["value"] for entry in weight_series[-3:]]
    spread = max(last_three) - min(last_three)
    if spread < 0.4:
        return "Plateau detected. Consider changing calories, sleep, or training intensity."
    return "No plateau detected."


def calculate_weight_lost(weight_series: list[dict]) -> float:
    if len(weight_series) < 2:
        return 0
    return max(0, weight_series[0]["value"] - weight_series[-1]["value"])
