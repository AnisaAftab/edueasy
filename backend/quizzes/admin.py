from django.contrib import admin
from .models import Quiz, Question, Attempt
admin.site.register([Quiz, Question, Attempt])
