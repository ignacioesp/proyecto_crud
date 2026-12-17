from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView, LogoutView
from rest_framework.authtoken.views import obtain_auth_token

from .health import healthz


urlpatterns = [

    path('admin/', admin.site.urls),

    path('healthz/', healthz, name='healthz'),

    path(
        'login/',
        LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        LogoutView.as_view(),
        name='logout'
    ),

    path(
        '',
        include('productos.urls')
    ),

    path("api/", include("productos.api_urls")),
    path("api/token/", obtain_auth_token, name="api-token"
    ),



]