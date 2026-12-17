from django.urls import path
from .views import OrganizationListCreateView, OrganizationDetailView, OrganizationMembersView, OrganizationSubscriptionView, PlanCatalogView
urlpatterns = [
    path('organizations/', OrganizationListCreateView.as_view(), name='organization-list-create'),
    path('organizations/<int:pk>/', OrganizationDetailView.as_view(), name='organization-detail'),
    path('organizations/<int:pk>/members/', OrganizationMembersView.as_view(), name='organization-members'),
    path('organizations/<int:pk>/subscription/', OrganizationSubscriptionView.as_view(), name='organization-subscription'),
    path('billing/plans/', PlanCatalogView.as_view(), name='plan-catalog'),
]
