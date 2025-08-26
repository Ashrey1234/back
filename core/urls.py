# from django.urls import path, include
# from rest_framework.routers import DefaultRouter
# from .views import (
#     UserViewSet, PaymentViewSet, FeeStructureViewSet,
#     ApplicationViewSet, DocumentViewSet, CertificateViewSet,
#     LoginView, RegisterView, LogoutView,
#     PDFTemplateListView, GenerateControlNumberView,
#     ApplicationSummaryView, AdminUserViewSet, AdminStatsView
# )
# from django.conf import settings
# from django.conf.urls.static import static

# router = DefaultRouter()
# router.register(r'users', UserViewSet)
# router.register(r'fees', FeeStructureViewSet)
# router.register(r'payments', PaymentViewSet)
# router.register(r'applications', ApplicationViewSet)
# router.register(r'documents', DocumentViewSet)
# router.register(r'certificates', CertificateViewSet)

# router.register(r'documents', DocumentViewSet, basename='documents')


# admin_router = DefaultRouter()
# admin_router.register(r'admin/users', AdminUserViewSet, basename='admin-users')

# urlpatterns = [
#     path('', include(router.urls)),
#     path('auth/login/', LoginView.as_view(), name="login"),
#     path('auth/register/', RegisterView.as_view(), name="register"),
#     path('auth/logout/', LogoutView.as_view(), name="logout"),

#     path('applications/summary/', ApplicationSummaryView.as_view(), name="application-summary"),
#     path('pdf-templates/', PDFTemplateListView.as_view(), name="pdf-templates"),
#     path('generate-control-number/', GenerateControlNumberView.as_view(), name="generate-control-number"),

#     path('admin/stats/', AdminStatsView.as_view(), name="admin-stats"),
#     path('', include(admin_router.urls)),
# ]

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)



from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, PaymentViewSet, FeeStructureViewSet,
    ApplicationViewSet, DocumentViewSet, CertificateViewSet,
    LoginView, RegisterView, LogoutView,
    PDFTemplateListView, GenerateControlNumberView,
    ApplicationSummaryView, AdminUserViewSet, AdminStatsView
)
from django.conf import settings
from django.conf.urls.static import static

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'fees', FeeStructureViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'applications', ApplicationViewSet)
router.register(r'documents', DocumentViewSet)   # 👈 only once
router.register(r'certificates', CertificateViewSet)

admin_router = DefaultRouter()
admin_router.register(r'admin/users', AdminUserViewSet, basename='admin-users')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', LoginView.as_view(), name="login"),
    path('auth/register/', RegisterView.as_view(), name="register"),
    path('auth/logout/', LogoutView.as_view(), name="logout"),

    path('applications/summary/', ApplicationSummaryView.as_view(), name="application-summary"),
    path('pdf-templates/', PDFTemplateListView.as_view(), name="pdf-templates"),
    path('generate-control-number/', GenerateControlNumberView.as_view(), name="generate-control-number"),

    path('admin/stats/', AdminStatsView.as_view(), name="admin-stats"),
    path('', include(admin_router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
