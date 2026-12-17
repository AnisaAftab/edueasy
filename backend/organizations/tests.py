from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from .models import Organization, Membership

User = get_user_model()

class OrganizationIsolationTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='owner', email='owner@example.com', password='StrongPass123', role='teacher')
        self.outsider = User.objects.create_user(username='outsider', email='outside@example.com', password='StrongPass123')
        self.org = Organization.objects.create(name='North Campus', created_by=self.admin)
        Membership.objects.create(organization=self.org, user=self.admin, role='admin')
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=self.outsider).key)

    def test_non_member_cannot_read_organization(self):
        response = self.client.get(f'/api/organizations/{self.org.id}/')
        self.assertEqual(response.status_code, 403)

    def test_non_member_cannot_list_members(self):
        response = self.client.get(f'/api/organizations/{self.org.id}/members/')
        self.assertEqual(response.status_code, 403)

    def test_plan_catalog_is_public(self):
        response = self.client.get('/api/billing/plans/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any(plan['code'] == 'institution_pro' for plan in response.data))
