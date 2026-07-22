import six
import pytz
import datetime
import traceback
from django.conf import settings
from django.core.mail import EmailMessage
from django.contrib.auth import get_user_model
from django.template.loader import render_to_string  
from django.utils.encoding import force_bytes, force_str
from django.contrib.sites.shortcuts import get_current_site  
from django.contrib.auth.tokens import PasswordResetTokenGenerator  
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode 

# This class is responsible for generating tokens for account activation link
class TokenGenerator(PasswordResetTokenGenerator):  
    def _make_hash_value(self, user, timestamp):  
        return (  
            six.text_type(user.pk) + six.text_type(timestamp) +  
            six.text_type(user.is_active)  
        )  
    
account_activation_token = TokenGenerator()  

# This method is responsible for generating and transmitting the user activation link 
def sendAccountActivationLink(request,user,email):
    try:
        # Get the domain of the current site  
        current_site = get_current_site(request)  
        mail_subject = 'Account Activation Link '  
        message = render_to_string('users/acc_active_email.html',
                  {  
                    'user'  : user,  
                    'domain': '172.16.200.1',  
                    'uid'   : urlsafe_base64_encode(force_bytes(user.pk)),  
                    'token' : account_activation_token.make_token(user),  
                  })  
        activation_email = EmailMessage(mail_subject, message, to=[email])  
        activation_email.send()  

        user.profile.act_link_send_time = datetime.datetime.now(pytz.timezone("Asia/Kolkata"))
        user.save()
        return True
    except Exception:
        if settings.DEBUG:
            print(traceback.format_exc()) 
        return False
    
# This method is responsible for activating user account
def activateUserAccount(uidb64, token):
    try:
        User = get_user_model()
        try:  
            uid = force_str(urlsafe_base64_decode(uidb64))  
            user = User.objects.get(pk=uid)  
        except(TypeError, ValueError, OverflowError, User.DoesNotExist):  
            user = None  

        if user is not None and account_activation_token.check_token(user, token):  
            user.is_active = True 
            user.profile.act_date = datetime.datetime.now(pytz.timezone("Asia/Kolkata"))
            user.save()  
            return True
        else:
            return False
    except Exception:   
        if settings.DEBUG:
            print(traceback.format_exc()) 
        return None