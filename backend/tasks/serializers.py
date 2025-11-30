from rest_framework import serializers

class TaskSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=200)
    due_date = serializers.DateField()     # "YYYY-MM-DD"
    estimated_hours = serializers.FloatField()
    importance = serializers.IntegerField(min_value=1, max_value=10)
    # list of task IDs (we won't deeply use them now, just count)
    dependencies = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        allow_empty=True,
    )