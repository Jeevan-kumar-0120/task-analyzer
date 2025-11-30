from django.test import TestCase
from .scoring import calculate_task_score
from datetime import date, timedelta

class ScoringTests(TestCase):
    def test_near_deadline_has_higher_score(self):
        today = date.today()
        task_soon = {
            "title": "Soon task",
            "due_date": (today + timedelta(days=1)).strftime("%Y-%m-%d"),
            "estimated_hours": 2,
            "importance": 5,
            "dependencies": [],
        }
        task_later = {
            "title": "Later task",
            "due_date": (today + timedelta(days=10)).strftime("%Y-%m-%d"),
            "estimated_hours": 2,
            "importance": 5,
            "dependencies": [],
        }

        score_soon = calculate_task_score(task_soon)
        score_later = calculate_task_score(task_later)
        self.assertGreater(score_soon, score_later)

    def test_high_importance_beats_low_importance(self):
        today = date.today()
        base = {
            "due_date": (today + timedelta(days=3)).strftime("%Y-%m-%d"),
            "estimated_hours": 3,
            "dependencies": [],
        }
        low = {**base, "title": "Low", "importance": 3}
        high = {**base, "title": "High", "importance": 9}

        score_low = calculate_task_score(low)
        score_high = calculate_task_score(high)
        self.assertGreater(score_high, score_low)

    def test_task_with_dependencies_gets_bonus(self):
        today = date.today()
        no_deps = {
            "title": "No deps",
            "due_date": (today + timedelta(days=5)).strftime("%Y-%m-%d"),
            "estimated_hours": 2,
            "importance": 6,
            "dependencies": [],
        }
        with_deps = {
            "title": "With deps",
            "due_date": (today + timedelta(days=5)).strftime("%Y-%m-%d"),
            "estimated_hours": 2,
            "importance": 6,
            "dependencies": [1, 2],  # pretend other tasks depend on this
        }

        score_no_deps = calculate_task_score(no_deps)
        score_with_deps = calculate_task_score(with_deps)
        self.assertGreater(score_with_deps, score_no_deps)