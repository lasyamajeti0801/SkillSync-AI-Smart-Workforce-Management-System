"""Admin registration for training models."""

from django.contrib import admin

from .models import LearningPath, TrainingCourse, TrainingEnrollment, TrainingFeedback

admin.site.register(TrainingCourse)
admin.site.register(LearningPath)
admin.site.register(TrainingEnrollment)
admin.site.register(TrainingFeedback)
