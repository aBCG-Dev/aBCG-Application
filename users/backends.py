import pytz
import datetime
import traceback
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.backends import ModelBackend


from .models import CustomUser

# This class is authenticate user based on their supplied credentials
class CustomUserAuthBackend(ModelBackend):
    def authenticate(self, request, **kwargs):
        try:
            # Retrieve the user credentials supplied in login form
            email    = kwargs['username']
            password = kwargs['password']

            # Retrieve the user details from database
            UserModel = get_user_model()           
            user = UserModel.objects.get(email=email)
            
            # If user exists
            if user:
                # If the user account was activated but now it is suspended
                if user.profile.act_date and not user.is_active:
                    messages.warning(request, f'Account is temporarily suspended. Please contact with the administartor !!!')
                    return None
                
                # If the user account is not yet activated
                if not user.profile.act_date and not user.is_active:
                    # If so far no activation link is sent
                    if not user.profile.act_link_send_time:
                        # Send the activation link for the first time
                        status = utility.sendAccountActivationLink(request,user,email)
                        
                        # If the email is sent successfully
                        if status:
                            messages.warning(request, f'Account is not yet activated. A new account activation link is send to {email} !!!')
                        else:
                            messages.error(request, f'Failed to send the account activation link to {email} !!!')
                        
                        return None
                    # If at lest one activation link was sent
                    else:
                        # Get the timestamp of the last activation link send via email
                        last_act_link_timestamp = user.profile.act_link_send_time
                    
                        # Calculate the time elapsed so far from the last link send time 
                        seconds_elapsed = (datetime.datetime.now(pytz.timezone("Asia/Kolkata"))-last_act_link_timestamp).seconds
                    
                        # If the last account activation link gets suspended
                        if seconds_elapsed>settings.PASSWORD_RESET_TIMEOUT:
                            # Send a new activation link via email 
                            status = utility.sendAccountActivationLink(request,user,email)

                            # If the email is sent successfully
                            if status:
                                # Update the timestamp to the link send time in profile 
                                user.profile.act_link_send_time = datetime.datetime.now(pytz.timezone("Asia/Kolkata"))
                                user.save()
                                messages.warning(request, f'Account is not yet activated. A new account activation link is send to {email} !!!')
                            else:
                                messages.error(request, f'Failed to send the account activation link to {email} !!!')
                        
                        # If the last account activation link is still active
                        else:
                            messages.warning(request, f'Account is not yet activated. An account link is already send to {email} !!!')
                            messages.warning(request, f'A new account activation link only be send after expiration of the previous link [After {settings.PASSWORD_RESET_TIMEOUT-seconds_elapsed} sec.]')
                
                    return None

                # If the user account is ACTIVE
                if user.is_active:
                    # Check for password
                    if user.check_password(password) is True:
                        # Return the user object
                        return user
                    else:
                        # Password is not valid
                        messages.error(request, 'Authentication Failed: Incorrect Username or Password !!!')
                        return None
            # If user does not exists
            else:
                messages.error(request, 'Authentication Failed: Incorrect Username or Password !!!')
                return None
            
        # If any exception arises
        except Exception:
            if settings.DEBUG:
                print(traceback.format_exc()) 
            messages.error(request, 'Authentication failed due to unknown reason. Please contact with the administrator.')
            return None

    def get_user(self, user_id):
        try:
            return CustomUser.objects.get(pk=user_id)
        except CustomUser.DoesNotExist:
            return None
        