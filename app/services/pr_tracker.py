from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.workout import WorkoutSet, WorkoutExercise, PersonalRecord, PRCategory
from app.services.calculations import epley_1rm, set_volume


def check_and_record_prs(db: Session, user_id: int, exercise_id: int, new_set: WorkoutSet) -> list[PersonalRecord]:
    """
    Call after a set is logged. Compares against the user's historical best
    for this exercise across heaviest weight, most reps, highest volume, and
    estimated 1RM, and inserts a PersonalRecord row for any category beaten.
    Returns the list of newly-created PRs (empty if none).
    """
    if new_set.weight_kg is None or new_set.reps is None:
        return []

    new_prs: list[PersonalRecord] = []

    candidates = {
        PRCategory.heaviest_weight: new_set.weight_kg,
        PRCategory.most_reps: float(new_set.reps),
        PRCategory.highest_volume: set_volume(new_set.weight_kg, new_set.reps),
        PRCategory.estimated_1rm: epley_1rm(new_set.weight_kg, new_set.reps),
    }

    for category, value in candidates.items():
        best = db.execute(
            select(PersonalRecord)
            .where(
                PersonalRecord.user_id == user_id,
                PersonalRecord.exercise_id == exercise_id,
                PersonalRecord.category == category,
            )
            .order_by(PersonalRecord.value.desc())
            .limit(1)
        ).scalar_one_or_none()

        if best is None or value > best.value:
            pr = PersonalRecord(
                user_id=user_id,
                exercise_id=exercise_id,
                category=category,
                value=value,
                previous_value=best.value if best else None,
            )
            db.add(pr)
            new_prs.append(pr)

    if new_prs:
        db.commit()
        for pr in new_prs:
            db.refresh(pr)

    return new_prs
