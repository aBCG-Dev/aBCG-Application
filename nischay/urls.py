
from django.contrib import admin
from django.urls import include, path
from django.shortcuts import redirect


def home(request):
    return redirect('users:login')


urlpatterns = [
    path('', home, name='home'),
    path('captcha/', include('captcha.urls')),
    path('admin/', admin.site.urls),
    path('users/', include('users.urls', namespace='users')),
    path('eptb/', include('eptb.urls', namespace='eptb')),   
]
