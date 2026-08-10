from sqlalchemy.orm import Session
from app.models.workout import Exercise, MuscleCategory, Difficulty
from app.models.nutrition import Food
from app.models.misc import Achievement
from app.models.user import User, Profile, UserRole, Gender, FitnessLevel, Goal, ActivityLevel
from app.core.security import hash_password
from app.services.calculations import calculate_all_metrics

def seed_database(db: Session):
    # 1. Seed Exercises
    existing_ex = {e.name for e in db.query(Exercise).all()}
    exercises_data = [
        ("Barbell Bench Press", MuscleCategory.chest, Difficulty.intermediate, "Classic chest multi-joint pressing movement."),
        ("Incline Dumbbell Press", MuscleCategory.chest, Difficulty.intermediate, "Targets upper chest pectoralis major."),
        ("Chest Flyes (Cable/Dumbbell)", MuscleCategory.chest, Difficulty.beginner, "Isolation movement for chest stretch and contraction."),
        ("Push-ups", MuscleCategory.chest, Difficulty.beginner, "Bodyweight chest and core exercise."),
        ("Barbell Squat", MuscleCategory.legs, Difficulty.intermediate, "King of leg exercises for quads and glutes."),
        ("Leg Press", MuscleCategory.legs, Difficulty.beginner, "Machine leg press for heavy leg volume."),
        ("Romanian Deadlift", MuscleCategory.legs, Difficulty.intermediate, "Targets hamstrings and glutes through hip hinge."),
        ("Leg Extensions", MuscleCategory.legs, Difficulty.beginner, "Quad isolation machine exercise."),
        ("Lying Leg Curls", MuscleCategory.legs, Difficulty.beginner, "Hamstring isolation exercise."),
        ("Standing Calf Raises", MuscleCategory.legs, Difficulty.beginner, "Calf muscle hypertrophy exercise."),
        ("Conventional Deadlift", MuscleCategory.back, Difficulty.advanced, "Full posterior chain compound pull."),
        ("Lat Pulldown", MuscleCategory.back, Difficulty.beginner, "Vertical pulling exercise for back width."),
        ("Pull-ups", MuscleCategory.back, Difficulty.intermediate, "Bodyweight vertical pull."),
        ("Barbell Row", MuscleCategory.back, Difficulty.intermediate, "Horizontal pulling for back thickness."),
        ("Seated Cable Row", MuscleCategory.back, Difficulty.beginner, "Mid-back and lat rowing movement."),
        ("Overhead Press", MuscleCategory.shoulders, Difficulty.intermediate, "Standing strict shoulder press."),
        ("Dumbbell Lateral Raise", MuscleCategory.shoulders, Difficulty.beginner, "Isolates lateral deltoids for shoulder width."),
        ("Face Pulls", MuscleCategory.shoulders, Difficulty.beginner, "Rear deltoid and upper back postural exercise."),
        ("Barbell Bicep Curl", MuscleCategory.biceps, Difficulty.beginner, "Bicep builder."),
        ("Incline Dumbbell Curl", MuscleCategory.biceps, Difficulty.intermediate, "Long head bicep stretch curl."),
        ("Tricep Rope Pushdown", MuscleCategory.triceps, Difficulty.beginner, "Tricep cable isolation."),
        ("Skull Crushers (EZ-Bar)", MuscleCategory.triceps, Difficulty.intermediate, "Tricep long-head builder."),
        ("Hanging Leg Raise", MuscleCategory.abs, Difficulty.intermediate, "Core and hip flexor strength."),
        ("Plank", MuscleCategory.abs, Difficulty.beginner, "Isometric core stabilizer."),
    ]
    for name, cat, diff, inst in exercises_data:
        if name not in existing_ex:
            db.add(Exercise(name=name, category=cat, difficulty=diff, instructions=inst))
    db.commit()

    # 2. Seed Foods (Accurate USDA Macro Profiles)
    existing_foods = {f.name for f in db.query(Food).all()}
    foods_data = [
        # Name, Serving(g), Cal, Prot, Carbs, Fat, Fiber
        ("Chicken Breast (Boneless, Grilled)", 100.0, 165.0, 31.0, 0.0, 3.6, 0.0),
        ("Chicken Thigh (Skinless, Cooked)", 100.0, 209.0, 26.0, 0.0, 10.9, 0.0),
        ("Lean Ground Beef (90/10 Cooked)", 100.0, 215.0, 26.2, 0.0, 11.5, 0.0),
        ("Beef Sirloin Steak (Grilled)", 100.0, 207.0, 26.7, 0.0, 10.4, 0.0),
        ("Atlantic Salmon (Cooked)", 100.0, 206.0, 22.1, 0.0, 12.3, 0.0),
        ("Tuna (Canned in Water, Drained)", 100.0, 116.0, 25.5, 0.0, 1.0, 0.0),
        ("Large Whole Egg (1 egg ~ 50g)", 50.0, 72.0, 6.3, 0.4, 4.8, 0.0),
        ("Liquid Egg Whites", 100.0, 52.0, 11.0, 0.7, 0.2, 0.0),
        ("Whey Protein Isolate Powder", 30.0, 115.0, 25.0, 1.0, 0.5, 0.0),
        ("Micellar Casein Protein Powder", 30.0, 110.0, 24.0, 1.5, 0.5, 0.0),
        ("Rolled Oats (Raw)", 100.0, 389.0, 16.9, 66.3, 6.9, 10.6),
        ("Jasmine White Rice (Cooked)", 100.0, 130.0, 2.7, 28.2, 0.3, 0.4),
        ("Brown Rice (Cooked)", 100.0, 112.0, 2.6, 23.5, 0.9, 1.8),
        ("Sweet Potato (Baked)", 100.0, 90.0, 2.0, 20.7, 0.1, 3.3),
        ("Russet White Potato (Baked)", 100.0, 93.0, 2.5, 21.2, 0.1, 2.2),
        ("Whole Wheat Bread (1 slice ~ 40g)", 40.0, 95.0, 4.0, 18.0, 1.1, 2.7),
        ("Non-Fat Greek Yogurt (0%)", 170.0, 100.0, 18.0, 6.0, 0.0, 0.0),
        ("Low-Fat Cottage Cheese (2%)", 100.0, 81.0, 11.5, 4.7, 2.3, 0.0),
        ("Cheddar Cheese (Full Fat)", 30.0, 120.0, 7.0, 0.4, 9.5, 0.0),
        ("Whole Milk (3.25%)", 240.0, 149.0, 7.7, 11.7, 8.0, 0.0),
        ("Unsweetened Almond Milk", 240.0, 30.0, 1.0, 1.0, 2.5, 0.5),
        ("Natural Peanut Butter", 32.0, 190.0, 8.0, 7.0, 16.0, 2.0),
        ("Whole Almonds (Raw)", 30.0, 172.0, 6.3, 6.1, 15.0, 3.5),
        ("Avocado (Fresh)", 100.0, 160.0, 2.0, 8.5, 14.7, 6.7),
        ("Extra Virgin Olive Oil", 14.0, 119.0, 0.0, 0.0, 13.5, 0.0),
        ("Steamed Broccoli", 100.0, 35.0, 2.4, 7.2, 0.4, 3.3),
        ("Fresh Spinach (Raw)", 100.0, 23.0, 2.9, 3.6, 0.4, 2.2),
        ("Banana (Medium ~ 118g)", 118.0, 105.0, 1.3, 27.0, 0.3, 3.1),
        ("Honeycrisp Apple (Medium)", 150.0, 95.0, 0.5, 25.0, 0.3, 4.4),
        ("Fresh Blueberries", 100.0, 57.0, 0.7, 14.5, 0.3, 2.4),
        ("Whey Protein Crisp Bar", 60.0, 210.0, 20.0, 22.0, 7.0, 10.0),
    ]
    for name, s_g, cal, p, c, f, fib in foods_data:
        if name not in existing_foods:
            db.add(Food(
                name=name, serving_size_g=s_g, calories=cal,
                protein_g=p, carbs_g=c, fat_g=f, fiber_g=fib, is_public=True
            ))
    db.commit()

    # 3. Seed Achievements
    if db.query(Achievement).count() == 0:
        achievements = [
            Achievement(code="first_workout", name="First Step", description="Logged your very first workout session!", icon="⚡", category="workout"),
            Achievement(code="club_100", name="100kg Club", description="Achieved a 100kg+ 1RM on any major compound lift!", icon="🔥", category="pr"),
            Achievement(code="hydration_hero", name="Hydration Hero", description="Logged 2,500ml+ water in a single day!", icon="💧", category="nutrition"),
            Achievement(code="streak_7", name="Unstoppable Streak", description="Maintained a 7-day workout or logging streak!", icon="👑", category="consistency"),
            Achievement(code="macro_master", name="Macro Master", description="Hit your daily protein target within 5% precision!", icon="🎯", category="nutrition"),
        ]
        db.add_all(achievements)
        db.commit()

    # 4. Seed Demo User
    demo_user = db.query(User).filter(User.email == "demo@fitai.com").first()
    if not demo_user:
        demo_user = User(
            email="demo@fitai.com",
            hashed_password=hash_password("password123"),
            role=UserRole.user,
            is_active=True,
            onboarding_complete=True,
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)

        metrics = calculate_all_metrics(
            weight_kg=78.5, height_cm=178.0, age=26, gender=Gender.male,
            goal=Goal.muscle_gain, activity_level=ActivityLevel.moderate
        )

        profile = Profile(
            user_id=demo_user.id,
            name="Alex Mercer",
            gender=Gender.male,
            fitness_level=FitnessLevel.intermediate,
            goal=Goal.muscle_gain,
            activity_level=ActivityLevel.moderate,
            height_cm=178.0,
            weight_kg=78.5,
            target_weight_kg=82.0,
            age=26,
            bmi=metrics["bmi"],
            bmr=metrics["bmr"],
            tdee=metrics["tdee"],
            calorie_target=metrics["calorie_target"],
            protein_target_g=metrics["protein_target_g"],
        )
        db.add(profile)
        db.commit()
