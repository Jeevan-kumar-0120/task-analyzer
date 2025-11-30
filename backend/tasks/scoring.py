from datetime import datetime, date, timedelta

def calculate_task_score(task_data):
    """
    task_data is a dict with keys:
    title, due_date (YYYY-MM-DD string),
    estimated_hours, importance, dependencies (list of ids)
    """

    # --- Urgency based on due date ---
    due_str = task_data.get("due_date")
    try:
        due_date = datetime.strptime(due_str, "%Y-%m-%d").date()
    except Exception:
        # invalid or missing date -> treat as low urgency
        due_date = date.today() + timedelta(days=30)

    days_until_due = (due_date - date.today()).days

    if days_until_due < 0:
        urgency_score = 15      # already late = very urgent
    else:
        urgency_score = max(0, 10 - days_until_due)  # nearer = higher

    # --- Importance (1–10, weighted more) ---
    importance = int(task_data.get("importance", 5))
    importance_score = importance * 2

    # --- Effort: quick wins (lower hours = higher score) ---
    hours = float(task_data.get("estimated_hours", 1))
    effort_score = 10 / (hours + 1)   # 1 hour -> 5, 3 hours -> 2.5 etc.

    # --- Dependencies: tasks that block others get some boost ---
    deps = task_data.get("dependencies", [])
    dependency_score = len(deps) * 3

    final_score = urgency_score + importance_score + effort_score + dependency_score
    return round(final_score, 2)