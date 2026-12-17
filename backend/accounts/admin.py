from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('EduEasy', {'fields': ('role','plan')}),)
    list_display = ('username','email','role','plan','is_staff')
