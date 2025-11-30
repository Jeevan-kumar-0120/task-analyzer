from django.db import models

class Task(models.Model):
    title = models.CharField(max_length=200)
    due_date = models.DateField()
    estimated_hours = models.FloatField()
    importance = models.IntegerField()
    # task can depend on other tasks (not required)
    dependencies = models.ManyToManyField('self', blank=True, symmetrical=False)

    def __str__(self):
        return self.title