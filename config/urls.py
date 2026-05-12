from django.contrib import admin
from django.urls import path, re_path, include
from rest_framework import permissions
from django.conf import settings
from django.conf.urls.static import static
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from drf_yasg.generators import OpenAPISchemaGenerator
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView
)
from billing.views import CreateChargeView


# 🔐 JWT Swagger uchun custom generator
class JWTSchemaGenerator(OpenAPISchemaGenerator):
    def get_security_definitions(self):
        security_definitions = super().get_security_definitions()
        security_definitions['Bearer'] = {
            'type': 'apiKey',
            'name': 'Authorization',
            'in': 'header',
            'description': 'JWT Token: Bearer <your_token_here>'
        }
        return security_definitions


# 📄 Swagger sozlamasi
schema_view = get_schema_view(
    openapi.Info(
        title="E-commerce API",
        default_version='v1',  # ✅ Versiyani to'g'ri formatda yozamiz
        description="Full API documentation for E-commerce platform",
        contact=openapi.Contact(email="vohid@gmail.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
    generator_class=JWTSchemaGenerator,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # 🔐 Django auth URLs (login, logout, password reset)
    path('accounts/', include('django.contrib.auth.urls')),

    # 📦 API v1 routes
    path('api/v1/', include('products.urls')),
    path('api/v1/sms-auth/', include('custom_auth.urls')),
    path('api/v1/custom_auth/', include('djoser.urls')),

    # 🔑 JWT Token endpoints
    path('api/v1/custom_auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/v1/custom_auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/v1/custom_auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    # 💳 To'lov tizimi
    path('api/v1/pay/', CreateChargeView.as_view(), name='create_charge'),

    # 📚 Swagger UI va Redoc
    path('', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    re_path(r'^swagger(?P<format>\.json|\.yaml)$',
            schema_view.without_ui(cache_timeout=0), name='schema-json'),
]

# 🖼️ MEDIA fayllarni servis qilish (faqat DEBUG=True bo'lganda)
# ⚠️ STATIC fayllar uchun bu kerak emas - Django runserver ularni avtomatik xizmat qiladi!
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)