from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Quiz, Attempt
from .serializers import QuizSerializer
from organizations.models import Membership, Organization

class QuizListView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        memberships = Membership.objects.filter(user=request.user, is_active=True)
        student_orgs = memberships.filter(role='student').values_list('organization_id', flat=True)
        teaching_orgs = memberships.filter(role__in=['admin', 'teacher']).values_list('organization_id', flat=True)
        if request.user.role == 'teacher' or memberships.filter(role__in=['admin', 'teacher']).exists():
            quizzes = Quiz.objects.filter(course__teacher=request.user) | Quiz.objects.filter(course__organization_id__in=teaching_orgs)
        else:
            enrolled_ids = request.user.enrollments.values_list('course_id', flat=True)
            quizzes = Quiz.objects.filter(course_id__in=enrolled_ids)
            if student_orgs.exists():
                quizzes = quizzes | Quiz.objects.filter(course__organization_id__in=student_orgs, course__is_published=True)
        return Response(QuizSerializer(quizzes.distinct(), many=True).data)


class QuizSubmitView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, quiz_id):
        try: quiz = Quiz.objects.select_related('course', 'course__organization').get(pk=quiz_id)
        except Quiz.DoesNotExist: return Response({'detail':'Quiz not found.'}, status=404)
        membership = Membership.objects.filter(organization=quiz.course.organization, user=request.user, is_active=True, role='student').first() if quiz.course.organization_id else None
        enrolled = quiz.course.enrollments.filter(student=request.user).exists()
        if not enrolled and not membership:
            return Response({'detail':'Enroll in this course or join its institution before attempting this quiz.'}, status=403)
        questions = list(quiz.questions.all()); answers = request.data.get('answers', {})
        score = sum(1 for q in questions if answers.get(str(q.id),'').upper() == q.correct_option)
        attempt = Attempt.objects.create(student=request.user, quiz=quiz, score=score, total=len(questions))
        return Response({'attempt_id':attempt.id,'score':score,'total':len(questions)})

class QuizCreateView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        from courses.models import Course
        from .models import Question
        try: course = Course.objects.get(pk=request.data.get('course'))
        except (Course.DoesNotExist, ValueError, TypeError): return Response({'detail':'Course not found.'}, status=404)
        membership = Membership.objects.filter(organization=course.organization, user=request.user, is_active=True, role__in=['admin', 'teacher']).first() if course.organization_id else None
        if course.teacher_id != request.user.id and not membership:
            return Response({'detail':'Only the course teacher or an institution administrator/teacher can create quizzes.'}, status=403)
        items = request.data.get('questions', [])
        if not items: return Response({'detail':'Add at least one question.'}, status=400)
        quiz = Quiz.objects.create(course=course, title=request.data.get('title','Untitled quiz'))
        for item in items:
            Question.objects.create(quiz=quiz, prompt=item.get('prompt',''), option_a=item.get('A',''), option_b=item.get('B',''), option_c=item.get('C',''), option_d=item.get('D',''), correct_option=item.get('correct','A').upper())
        return Response(QuizSerializer(quiz).data, status=201)

class StudyAssistantView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        question = str(request.data.get('question','')).strip()
        if not question: return Response({'detail':'Please enter a question.'}, status=400)
        if len(question) > 6000: return Response({'detail':'Please keep your question under 6,000 characters.'}, status=400)
        import os
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key)
                result = client.chat.completions.create(model='gpt-4o-mini', messages=[{'role':'system','content':'You are a friendly tutor. Explain concepts clearly and at an appropriate student level. Do not simply do graded work; teach the method.'},{'role':'user','content':question}])
                answer = result.choices[0].message.content
            except Exception:
                answer = 'The AI service is temporarily unavailable. Please try again later.'
        else:
            answer = 'AI is not configured yet. Add OPENAI_API_KEY to your backend environment to enable generated answers. For now, try breaking your question into smaller parts and include the subject and topic.'
        return Response({'answer':answer})
