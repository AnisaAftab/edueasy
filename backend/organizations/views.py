from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Organization, Membership, OrganizationSubscription
from .serializers import OrganizationSerializer, OrganizationCreateSerializer, MembershipSerializer, SubscriptionSerializer

class OrganizationListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return Organization.objects.filter(memberships__user=self.request.user, memberships__is_active=True, is_active=True).distinct().order_by('name')
    def get_serializer_class(self):
        return OrganizationCreateSerializer if self.request.method == 'POST' else OrganizationSerializer
    def get_serializer_context(self):
        return {**super().get_serializer_context(), 'request': self.request}
    @transaction.atomic
    def perform_create(self, serializer):
        organization = serializer.save(created_by=self.request.user)
        Membership.objects.create(organization=organization, user=self.request.user, role='admin')
        OrganizationSubscription.objects.create(organization=organization)

class OrganizationDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get_membership(self, request, pk):
        membership = Membership.objects.select_related('organization').filter(organization_id=pk, user=request.user, is_active=True, organization__is_active=True).first()
        if not membership:
            raise PermissionDenied('You do not belong to this institution.')
        return membership
    def get(self, request, pk):
        membership = self.get_membership(request, pk)
        org = membership.organization
        data = OrganizationSerializer(org, context={'request': request}).data
        data['my_role'] = membership.role
        return Response(data)

class OrganizationMembersView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request, pk):
        membership = Membership.objects.filter(organization_id=pk, user=request.user, is_active=True).first()
        if not membership:
            raise PermissionDenied('You do not belong to this institution.')
        return Response(MembershipSerializer(Membership.objects.filter(organization_id=pk, is_active=True).select_related('user').order_by('role', 'user__username'), many=True).data)
    def post(self, request, pk):
        membership = Membership.objects.filter(organization_id=pk, user=request.user, is_active=True, role='admin').first()
        if not membership:
            raise PermissionDenied('Only institution administrators can add members.')
        from django.contrib.auth import get_user_model
        User = get_user_model()
        email = (request.data.get('email') or '').strip().lower()
        role = request.data.get('role', 'student')
        if role not in {'teacher', 'student'}:
            return Response({'detail': 'Role must be teacher or student.'}, status=status.HTTP_400_BAD_REQUEST)
        user = User.objects.filter(email__iexact=email).first()
        if not user:
            return Response({'detail': 'No account exists for this email. Ask the person to register first.'}, status=status.HTTP_404_NOT_FOUND)
        member, created = Membership.objects.get_or_create(organization_id=pk, user=user, defaults={'role': role})
        if not created and not member.is_active:
            member.is_active, member.role = True, role
            member.save(update_fields=['is_active', 'role'])
        elif not created:
            return Response({'detail': 'This user is already a member.'}, status=status.HTTP_409_CONFLICT)
        return Response(MembershipSerializer(member).data, status=status.HTTP_201_CREATED)

class OrganizationSubscriptionView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request, pk):
        membership = Membership.objects.filter(organization_id=pk, user=request.user, is_active=True).first()
        if not membership:
            raise PermissionDenied('You do not belong to this institution.')
        subscription, _ = OrganizationSubscription.objects.get_or_create(organization_id=pk)
        return Response(SubscriptionSerializer(subscription).data)

class PlanCatalogView(APIView):
    permission_classes = [permissions.AllowAny]
    def get(self, request):
        return Response([
            {'code': 'free', 'name': 'Free', 'audience': 'Individuals', 'features': ['Course discovery', 'Basic quizzes', 'Study notes']},
            {'code': 'premium', 'name': 'Premium', 'audience': 'Individuals', 'features': ['Advanced AI study tools', 'Detailed progress insights', 'Expanded learning tools']},
            {'code': 'institution_free', 'name': 'Institution Free', 'audience': 'Institutions', 'features': ['Institution workspace', 'Member management', 'Shared courses']},
            {'code': 'institution_pro', 'name': 'Institution Pro', 'audience': 'Institutions', 'features': ['Advanced analytics', 'Expanded administration', 'Priority support']},
            {'code': 'institution_enterprise', 'name': 'Enterprise', 'audience': 'Institutions', 'features': ['Custom deployment options', 'Advanced controls', 'Dedicated support']},
        ])
