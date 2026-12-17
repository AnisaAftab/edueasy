from django.urls import path
from .views import QuizListView, QuizSubmitView, QuizCreateView, StudyAssistantView
urlpatterns = [path('quizzes/', QuizListView.as_view()), path('quizzes/create/', QuizCreateView.as_view()), path('quizzes/<int:quiz_id>/submit/', QuizSubmitView.as_view()), path('assistant/', StudyAssistantView.as_view())]
