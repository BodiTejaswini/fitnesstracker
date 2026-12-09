
from django.db import models
from django.conf import settings


class FitnessRecord(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    date = models.DateTimeField(auto_now_add=True)
    weight = models.FloatField()
    height = models.FloatField()
    steps = models.PositiveIntegerField()
    exercise_duration = models.PositiveIntegerField()
    bmi = models.FloatField()
    calories_burned = models.FloatField()

    def __str__(self):
        return f"Fitness Record - {self.date:%Y-%m-%d}"
