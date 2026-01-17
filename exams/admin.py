from django.contrib import admin
from .models import Course, Exam, Question, Result

admin.site.register(Course)
admin.site.register(Exam)
admin.site.register(Question)
admin.site.register(Result)
