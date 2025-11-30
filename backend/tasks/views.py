from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .serializers import TaskSerializer
from .scoring import calculate_task_score

# to remember last analyzed tasks for /suggest endpoint
LAST_SCORED_TASKS = []

@api_view(["POST"])
def analyze_tasks(request):
    """
    Accepts a list of tasks and returns them sorted by priority score.
    """
    serializer = TaskSerializer(data=request.data, many=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    tasks = serializer.validated_data
    scored_tasks = []

    for task in tasks:
        score = calculate_task_score(task)
        task_with_score = dict(task)
        task_with_score["score"] = score
        scored_tasks.append(task_with_score)

    scored_tasks.sort(key=lambda t: t["score"], reverse=True)

    # save for suggest endpoint
    global LAST_SCORED_TASKS
    LAST_SCORED_TASKS = scored_tasks

    return Response(scored_tasks, status=status.HTTP_200_OK)


@api_view(["GET"])
def suggest_tasks(request):
    """
    Returns top 3 tasks user should work on today, with explanations.
    Uses the last analyzed list from /api/tasks/analyze/.
    """
    if not LAST_SCORED_TASKS:
        return Response(
            {"detail": "No tasks analyzed yet. Call /api/tasks/analyze/ first."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    top_three = LAST_SCORED_TASKS[:3]
    suggestions = []

    for task in top_three:
        reason_parts = []
        if task["importance"] >= 8:
            reason_parts.append("high importance")
        if task["estimated_hours"] <= 2:
            reason_parts.append("low effort (quick win)")
        # days until due is not stored, so just mention due date
        reason_parts.append(f"due by {task['due_date']}")

        reason = " ; ".join(reason_parts)

        suggestions.append({
            **task,
            "reason": reason,
        })

    return Response(suggestions, status=status.HTTP_200_OK)