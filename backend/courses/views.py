from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Course, Enrollment, Note
from .serializers import CourseSerializer, NoteSerializer
from organizations.models import Membership

class CourseViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer
    def get_queryset(self):
        user = self.request.user
        memberships = Membership.objects.filter(user=user, is_active=True)
        member_org_ids = memberships.values_list('organization_id', flat=True)
        teaching_org_ids = memberships.filter(role__in=['admin', 'teacher']).values_list('organization_id', flat=True)
        public_courses = Course.objects.filter(is_published=True, organization__isnull=True)
        tenant_public = Course.objects.filter(is_published=True, organization_id__in=member_org_ids)
        if user.role == 'teacher' or memberships.filter(role__in=['admin', 'teacher']).exists():
            personal = Course.objects.filter(teacher=user, organization__isnull=True) if user.role == 'teacher' else Course.objects.none()
            tenant_teaching = Course.objects.filter(organization_id__in=teaching_org_ids)
            return (personal | tenant_teaching | tenant_public | public_courses).distinct().order_by('-created_at')
        return (public_courses | tenant_public | Course.objects.filter(organization_id__in=teaching_org_ids, teacher=user)).distinct().order_by('-created_at')

    def perform_create(self, serializer):
        from rest_framework.exceptions import PermissionDenied
        organization = serializer.validated_data.get('organization')
        if organization:
            membership = Membership.objects.filter(organization=organization, user=self.request.user, is_active=True, role__in=['admin', 'teacher']).first()
            if not membership:
                raise PermissionDenied('You need an administrator or teacher membership in this institution to create its courses.')
        elif self.request.user.role != 'teacher':
            raise PermissionDenied('Only teacher accounts can create personal courses.')
        serializer.save(teacher=self.request.user)
    @action(detail=True, methods=['post'])
    def enroll(self, request, pk=None):
        course = self.get_object()
        membership = Membership.objects.filter(organization=course.organization, user=request.user, is_active=True, role='student').first() if course.organization_id else None
        if request.user.role != 'student' and not membership: return Response({'detail':'Only students can enroll.'}, status=403)
        Enrollment.objects.get_or_create(student=request.user, course=course)
        return Response({'message':'Enrollment successful.'})
    @action(detail=True, methods=['get','post'])
    def notes(self, request, pk=None):
        course = self.get_object()
        if request.method == 'GET':
            return Response(NoteSerializer(course.notes.all(), many=True).data)
        membership = Membership.objects.filter(organization=course.organization, user=request.user, is_active=True, role__in=['admin', 'teacher']).first() if course.organization_id else None
        if course.teacher_id != request.user.id and not membership:
            return Response({'detail':'Only the course teacher or an institution administrator/teacher can add notes.'}, status=403)
        serializer = NoteSerializer(data={**request.data, 'course':course.id})
        serializer.is_valid(raise_exception=True); serializer.save()
        return Response(serializer.data, status=201)
