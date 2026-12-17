from django.contrib import admin
from .models import Course, Enrollment, Note
admin.site.register([Course, Enrollment, Note])
