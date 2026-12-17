from rest_framework import serializers
from .models import Course, Enrollment, Note

class CourseSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.username', read_only=True)
    enrolled = serializers.SerializerMethodField()
    class Meta:
        model = Course
        fields = ['id','title','description','category','teacher','teacher_name','organization','is_published','created_at','enrolled']
        read_only_fields = ['teacher','created_at']
    def get_enrolled(self, obj):
        user = self.context['request'].user
        return obj.enrollments.filter(student=user).exists() if user.is_authenticated else False

class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ['id','course','title','content','created_at']
        read_only_fields = ['created_at']
