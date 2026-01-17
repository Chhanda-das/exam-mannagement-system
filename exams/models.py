from django.db import models
from django.contrib.auth.models import User


# ------------------------
# Course Model
# ------------------------
class Course(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


# ------------------------
# Exam Model
# ------------------------
class Exam(models.Model):
    title = models.CharField(max_length=200)
    date = models.DateTimeField()
    duration_minutes = models.IntegerField()
    course = models.ForeignKey(Course, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.title} ({self.course.name})"


# ------------------------
# Question Model
# ------------------------
class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    text = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)

    CORRECT_OPTIONS = [
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
    ]
    correct_option = models.CharField(max_length=1, choices=CORRECT_OPTIONS)

    def __str__(self):
        return f"Q: {self.text[:50]}..."


# ------------------------
# Result Model
# ------------------------
# Result Model (Updated)
# ------------------------
class Result(models.Model):
    STATUS_CHOICES = (
        ('Passed', 'Passed'),
        ('Failed', 'Failed'),
        ('Cancelled', 'Cancelled'),
        ('Pending', 'Pending'),
    )

    student = models.ForeignKey(User, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    score = models.FloatField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    reason = models.CharField(max_length=255, blank=True, null=True)  # ✅ Add this
    date_taken = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'exam')

    def __str__(self):
        return f"{self.student.username} - {self.exam.title} ({self.status})"

