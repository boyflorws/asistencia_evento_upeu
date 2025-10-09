from django.db import models
from django.utils import timezone

class Student(models.Model):
    dni = models.CharField(max_length=12, unique=True, db_index=True)
    full_name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.dni} – {self.full_name}"

class Event(models.Model):
    name = models.CharField(max_length=120)
    date = models.DateField()
    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.date})"

class Attendance(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='attendances')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    marked_at = models.DateTimeField(default=timezone.now)
    source = models.CharField(max_length=30, default='form')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['event', 'student'], name='unique_attendance_per_event')
        ]
        ordering = ['-marked_at']

    def __str__(self):
        return f"{self.student.dni} @ {self.event.name}"

class RecoveryDNI(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='recoveries')
    dni = models.CharField(max_length=12)
    typed_name = models.CharField(max_length=150, blank=True, help_text='Nombre (opcional) si no está en base')
    marked_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [models.Index(fields=['dni'])]
        ordering = ['-marked_at']

    def __str__(self):
        return f"RECOVERY {self.dni} @ {self.event.name}"
