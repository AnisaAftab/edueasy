from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from organizations.models import Organization, Membership
from .models import Course

User = get_user_model()

class InstitutionCourseIsolationTests(APITestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(username='campus_teacher', email='teacher@campus.test', password='StrongPass123', role='teacher')
        self.student = User.objects.create_user(username='campus_student', email='student@campus.test', password='StrongPass123', role='student')
        self.outsider = User.objects.create_user(username='outside_student', email='outside@other.test', password='StrongPass123', role='student')
        self.org = Organization.objects.create(name='Campus One', created_by=self.teacher)
        Membership.objects.create(organization=self.org, user=self.teacher, role='admin')
        Membership.objects.create(organization=self.org, user=self.student, role='student')
        self.course = Course.objects.create(title='Private campus course', teacher=self.teacher, organization=self.org, is_published=True)

    def test_institution_member_can_see_course(self):
        token = Token.objects.create(user=self.student)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = self.client.get('/api/courses/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.course.id, [item['id'] for item in response.data])

    def test_non_member_cannot_see_institution_course(self):
        token = Token.objects.create(user=self.outsider)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = self.client.get('/api/courses/')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(self.course.id, [item['id'] for item in response.data])
