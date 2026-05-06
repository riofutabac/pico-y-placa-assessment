from django.db import models


class Consulta(models.Model):
    plate = models.CharField(max_length=15)
    date = models.DateField()
    time = models.TimeField()
    can_circulate = models.BooleanField()
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
