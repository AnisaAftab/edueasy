from django.contrib import admin
from .models import Organization, Membership, OrganizationSubscription

class MembershipInline(admin.TabularInline):
    model = Membership
    extra = 0

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'organization_type', 'is_active', 'created_at')
    search_fields = ('name', 'slug')
    inlines = [MembershipInline]

@admin.register(OrganizationSubscription)
class OrganizationSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('organization', 'plan', 'status', 'started_at')
    list_filter = ('plan', 'status')
