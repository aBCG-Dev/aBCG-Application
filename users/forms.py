from django import forms
from captcha.fields import CaptchaField
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm, PasswordResetForm
import re
from django import forms
import datetime


from .models import CustomUser, Profile, Gender, Section
from django.core.exceptions import ValidationError


class UserRegistrationForm(UserCreationForm):
	email 	= forms.EmailField()
	captcha = CaptchaField()

	class Meta:
		model = CustomUser
		fields = ['email','password1','password2']

class ProfileCreationForm(forms.ModelForm):
	sec_name  = forms.ModelChoiceField(label='Section',queryset=Section.objects.all().filter(sec_code__gt=2),required=True)
    
	def __init__(self, *args, **kwargs): 
		super(ProfileCreationForm,self).__init__(*args, **kwargs)
		self.fields['gender'].queryset = Gender.objects.filter(gen_id__gt=0)

	class Meta:
		model = Profile	
		fields = ['first_name','middle_name','last_name','gender','designation','mobile','dob']
		widgets = { 'dob': forms.widgets.DateInput(attrs={'type': 'date','max':(datetime.date.today()-datetime.timedelta(days=18*365))}),}

	def clean_mobile(self):
		mobile 	= self.cleaned_data.get('mobile')
		if mobile:
			if (mobile[0] == '0' and len(mobile)==11) or (mobile[:3] == '+91' and len(mobile)==13) or (len(mobile)==10):
				valid_mobile_no_pattern = re.compile("(0|\\+91)?[6-9][0-9]{9}")
				if valid_mobile_no_pattern.match(mobile):
					return mobile
			raise ValidationError("Not a valid mobile number (May Begins with 0 or +91 or starts with 6, 7,8, or 9 and followed by 9 digits. There will be no white spaces between these numbers")				
	
class CustomUserLoginForm(AuthenticationForm):
	username = forms.CharField(widget=forms.TextInput(attrs={'autocomplete':'off'}))
	password = forms.CharField(widget=forms.PasswordInput(attrs={'autocomplete':'off'}))
	captcha  = CaptchaField()

class CustomPasswordResetForm(PasswordResetForm):
	email = forms.CharField(widget=forms.TextInput(attrs={'autocomplete':'off'}))
	captcha  = CaptchaField()

class ProfileUpdateForm(forms.ModelForm):
	class Meta:
		model  = Profile
		fields = ['first_name','middle_name','last_name','image','mobile','is_mob_vis']

	def clean_mobile(self):
		mobile 	= self.cleaned_data.get('mobile')
		if mobile:
			if (mobile[0] == '0' and len(mobile)==11) or (mobile[:3] == '+91' and len(mobile)==13) or (len(mobile)==10):
				valid_mobile_no_pattern = re.compile("(0|\\+91)?[6-9][0-9]{9}")
				if valid_mobile_no_pattern.match(mobile):
					return mobile
			raise ValidationError("Not a valid mobile number (May Begins with 0 or +91 or starts with 6, 7,8, or 9 and followed by 9 digits. There will be no white spaces between these numbers")				
		
		return mobile
