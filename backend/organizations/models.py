from django.conf import settings
from django.db import models
from django.utils.text import slugify

class Organization(models.Model):
    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    organization_type = models.CharField(max_length=30, choices=[
        ('school', 'School'), ('college', 'College'), ('university', 'University'), ('training', 'Training provider')
    ], default='school')
    website = models.URLField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='created_organizations')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or 'institution'
            candidate, suffix = base, 2
            while Organization.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate, suffix = f'{base}-{suffix}', suffix + 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Membership(models.Model):
    ROLE_CHOICES = [('admin', 'Administrator'), ('teacher', 'Teacher'), ('student', 'Student')]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='organization_memberships')
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default='student')
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['organization', 'user'], name='unique_org_member')]
        indexes = [models.Index(fields=['user', 'organization', 'is_active'])]

    def __str__(self):
        return f'{self.user} · {self.organization} · {self.role}'

class OrganizationSubscription(models.Model):
    PLAN_CHOICES = [('institution_free', 'Institution Free'), ('institution_pro', 'Institution Pro'), ('institution_enterprise', 'Institution Enterprise')]
    STATUS_CHOICES = [('trialing', 'Trialing'), ('active', 'Active'), ('past_due', 'Past due'), ('cancelled', 'Cancelled')]
    organization = models.OneToOneField(Organization, on_delete=models.CASCADE, related_name='subscription')
    plan = models.CharField(max_length=30, choices=PLAN_CHOICES, default='institution_free')
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='active')
    started_at = models.DateTimeField(auto_now_add=True)
    renews_at = models.DateTimeField(null=True, blank=True)
    provider_customer_id = models.CharField(max_length=160, blank=True)
    provider_subscription_id = models.CharField(max_length=160, blank=True)

    def __str__(self):
        return f'{self.organization.name}: {self.get_plan_display()}'
