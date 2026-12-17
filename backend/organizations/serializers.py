from rest_framework import serializers
from .models import Organization, Membership, OrganizationSubscription

class MembershipSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    class Meta:
        model = Membership
        fields = ['id', 'username', 'email', 'role', 'joined_at']

class OrganizationSerializer(serializers.ModelSerializer):
    my_role = serializers.SerializerMethodField()
    member_count = serializers.IntegerField(source='memberships.count', read_only=True)
    plan = serializers.SerializerMethodField()
    class Meta:
        model = Organization
        fields = ['id', 'name', 'slug', 'organization_type', 'website', 'created_at', 'my_role', 'member_count', 'plan']
        read_only_fields = ['id', 'slug', 'created_at']
    def get_my_role(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        membership = obj.memberships.filter(user=request.user, is_active=True).first()
        return membership.role if membership else None
    def get_plan(self, obj):
        subscription = getattr(obj, 'subscription', None)
        return subscription.plan if subscription else 'institution_free'

class OrganizationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['name', 'organization_type', 'website']

class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationSubscription
        fields = ['plan', 'status', 'started_at', 'renews_at']
        read_only_fields = fields
