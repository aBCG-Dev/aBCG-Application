from django.urls import path
from . import views as user_views
from django.urls import re_path

app_name = 'users'

urlpatterns = [
    path('login/', user_views.CustomUserLoginView.as_view(), name='login'),
    path('logout/', user_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', user_views.UserDashboardView.as_view(), name='user-dashboard'),
    path('profile/update/<int:pk>/', user_views.ProfileUpdateView.as_view(), name="profile-update"),
    path('profile/update/<int:pk>/change-password/', user_views.change_password, name="change-password"),
]