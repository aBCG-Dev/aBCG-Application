import datetime
import traceback
from django.urls import reverse
from django.conf import settings
from django.contrib import messages
from django.views.generic import View, UpdateView
from django.contrib.auth import login,logout
from django.shortcuts import render, redirect
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count
from django.views.generic import ListView
from django.contrib.auth import update_session_auth_hash
from django.utils import timezone

from django.contrib.auth.models import Group 
from django.core.paginator import Paginator

 
from users.models import Profile, Section
from .models import CustomUser
from .backends import CustomUserAuthBackend
from .forms import UserRegistrationForm, ProfileCreationForm, CustomUserLoginForm, ProfileUpdateForm

# This class is responsible to show login screen & validate user credentials
class CustomUserLoginView(View):
	def get(self, request):
		return render(request, 'users/login.html', {'form': CustomUserLoginForm()})

    
	# This method is responsible for handling user login request
	def post(self, request):
		try:
			# Retrive the login form submitted by the user
			form = CustomUserLoginForm(request, data=request.POST)
			
			# If the login form is valid
			if form.is_valid():
				# Retieve the username and password form the submitted form
				uname  	= form.cleaned_data.get('username')
				passwd 	= form.cleaned_data.get('password')

				# Call the custom authentication backend 
				custom_auth_back = CustomUserAuthBackend()
				user 			 = custom_auth_back.authenticate(request,username=uname,password=passwd)

				# If the user is not valid, same login form is returned
				if user is None:
					return render(request,'users/login.html',{ 'form': form })
				
				try:
					form.confirm_login_allowed(user)
				except ValidationError:
					return render(request,'users/login.html',{ 'form': form })

				# Login session is created for the user
				login(request, user)

				# If the user has admin login privilege
				if request.user.is_staff:
					# Redirect to admin homepage
					return redirect(reverse('admin:index'))
				# If the user has no admin privilege
				else:
					# Redirect to user dashboard
					return redirect(reverse('users:user-dashboard'))
			
			# If the login form is not valid, redirect fresh login form 	
			else:
				return render(request,'users/login.html',{ 'form': form })
			
		except Exception:   
			messages.error(request, f'Login process is failed due to some unknown reason. Please contact your administrator.')
			if settings.DEBUG:
				print(traceback.format_exc()) 
			return redirect('users:login')
	
# This class is responsible to logout a user session
class LogoutView(View):
	def get(self, request):
		logout(request)
		return render(request,'users/logout.html')

# This class is responsible to show Dashboard for a user
class UserDashboardView(LoginRequiredMixin, View):
	template_name = 'users/user_dashboard.html'
	login_url = 'users:login'
	redirect_field_name = 'next'

	def get(self, request, *args, **kwargs):
		return render(request, self.template_name)

# This class is responsible to update user profile
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
	model = Profile
	form_class = ProfileUpdateForm
	template_name = 'users/profile.html'
	login_url = 'users:login'
	redirect_field_name = 'next'

	def get_context_data(self, **kwargs):
		context = super(ProfileUpdateView, self).get_context_data(**kwargs)
		context['profile'] = get_object_or_404(Profile, id=self.kwargs['pk'])
		return context


	def form_valid(self, form):
		try:
			profile = form.save(commit=False)
			profile.save()
			self.object = profile
			messages.success(self.request, 'SUCCESS: Profile details is updated successfully.')
			return redirect('users:profile-update', pk=self.object.id)
		except Exception as e:
			if settings.DEBUG:
				traceback.print_exc()
				messages.warning(self.request, 'ERROR: Failed to update profile details. ' + str(e))
			else:
				messages.warning(self.request, 'ERROR: Failed to update profile details.')
			return redirect('users:profile-update', pk=self.object.id)

@login_required
def profile(request):
	if request.method == 'POST':
		p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)

		if p_form.is_valid():
			p_form.save()
			messages.success(request, f'Profile information is updated for {request.user}')
		else:
			messages.error(request, f'Profile information is not updated for {request.user}')

		return redirect('users:profile-update', pk=request.user.profile.id)
	else:
		p_form = ProfileUpdateForm(instance=request.user.profile)

	context = {'p_form': p_form}

	return render(request, 'users/profile.html', context)

# This function is called when user change his or her login password

@login_required
def change_password(request, pk):
	profile = get_object_or_404(Profile, pk=pk)
	user = profile.user

	if request.method == 'POST':
		form = PasswordChangeForm(data=request.POST, user=user)
		if form.is_valid():
			user = form.save()
			update_session_auth_hash(request, user)
			messages.success(request, f'✅ Password updated successfully for "{user}"')
			return redirect('users:profile-update', pk=user.pk)
	else:
		form = PasswordChangeForm(user=user)

	return render(request, 'users/password_reset.html', {'form': form})