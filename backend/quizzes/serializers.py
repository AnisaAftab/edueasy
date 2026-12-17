from rest_framework import serializers
from .models import Quiz, Question
class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id','prompt','option_a','option_b','option_c','option_d']
class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    class Meta:
        model = Quiz
        fields = ['id','course','title','created_at','questions']
