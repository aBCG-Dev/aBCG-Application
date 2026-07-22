import os
from django.db import models
from django.db.models import Q
from django.conf import settings
from django.utils import timezone
#from django.contrib.auth import get_user_model
from django.contrib.auth.models import  Permission
from simple_history.models import HistoricalRecords

from django.contrib.auth.models import AbstractBaseUser,PermissionsMixin, BaseUserManager

# This function is called for saving the profile image updated by the user
def path_and_rename(instance, filename):
    upload_to   = settings.PROFILE_IMAGES
    ext         = filename.split('.')[-1]
    ext         = 'png'
    filename    = f'{instance.user.id}.{ext}'
    fullname    = os.path.join(settings.MEDIA_ROOT, upload_to, filename)

    if os.path.exists(fullname):
        os.remove(fullname)

    return os.path.join(upload_to, filename)

class CustomUserManager(BaseUserManager):
    def _create_user(self,email,password,**extra_fields):
        if not email:
            raise ValueError('Email is not provided')
        #if not password:
        #    raise ValueError('Password is not provided')  

        user = self.model(email = self.normalize_email(email),**extra_fields)

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_user(self, email, password, **extra_fields):
        extra_fields.setdefault('is_active',False)
        extra_fields.setdefault('is_staff',False)
        extra_fields.setdefault('is_superuser',False)

        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_active',True)
        extra_fields.setdefault('is_staff',True)
        extra_fields.setdefault('is_superuser',True)

        return self._create_user(email, password, **extra_fields)
    
class CustomUser(AbstractBaseUser, PermissionsMixin):
    email        = models.EmailField(max_length = 254, blank=False, verbose_name = "E-Mail", help_text='A valid E-Mail is required to create login credentials', default='', unique=True)
    is_active    = models.BooleanField(verbose_name = "ACTIVE", help_text='Check for account activation or uncheck to block user login', default=True)
    is_staff     = models.BooleanField(verbose_name = "ADMIN LOGIN", help_text='Check for allow admin portal login', default=False)
    is_superuser = models.BooleanField(verbose_name = "SUPER ADMIN", help_text='Check for allow super admin privileges', default=False)
    date_joined  = models.DateTimeField(default=timezone.now)
    objects      = CustomUserManager()

    USERNAME_FIELD = 'email'
    
    def __str__(self):
        # Check if profile and required attributes exist
        if self.profile.first_name:
            # Determine group label
            group_label = ""
            if self.groups.filter(name="ACO").exists():
                group_label = "ACO"
            elif self.groups.filter(name="DDO").exists():
                group_label = "DDO"
            elif self.groups.filter(name="HEAD_OF_OFFICE").exists():
                group_label = "Head of Office"
            elif self.groups.filter(name="STORE_INCHARGE").exists():
                group_label = "Store Incharge"
            

            # Return formatted string with optional group
            return f'{self.profile.first_name} {self.profile.middle_name} {self.profile.last_name} [{self.profile.designation.desig_name}, {self.profile.section}{f", {group_label}" if group_label else ""}]'
        else:
            # Fallback to email-based representation
            return f'{self.email} [{self.profile.designation}, {self.profile.section}]'

    class Meta:
        db_table = 'auth_user'
        verbose_name = '001_User'
        verbose_name_plural = '001_Users'
        ordering = ['profile__first_name']
         
class Gender(models.Model):
    gen_id = models.IntegerField(blank=False, verbose_name='Gender ID', help_text="Gender ID", default=0, unique=True)
    gender = models.CharField(max_length = 50, blank=False, null=False, verbose_name = "Gender", help_text='Gender of the participant', default='', unique=True)

    def __str__(self):
        return f'{self.gender}'
    
    class Meta:
        verbose_name = '005_Gender'
        verbose_name_plural = '005_Genders'

class MajorDesignation(models.Model):
    maj_desig_id            = models.PositiveIntegerField(blank=False, null=False, verbose_name='Major Disignation ID', help_text="Major Designation type id", default=0, unique=True)
    maj_desig_name          = models.CharField(max_length = 100, blank=False, null=False, verbose_name = "Major Designation", help_text='name of the major designation', default='', unique=True)
    maj_desig_description   = models.CharField(max_length = 500, blank=True, null=True, verbose_name = "Details", help_text='Details about the major designation and the general responsibility of this designation', default='')

    def __str__(self):
        return f'{self.maj_desig_name}'

    class Meta:
        verbose_name = '003_Cadre'
        verbose_name_plural = '003_Cadre'

class Designation(models.Model):
    desig_id            = models.PositiveIntegerField(blank=False, verbose_name='Disignation ID', help_text="Designation type id", default=0, unique=True)
    desig_maj           = models.ForeignKey(MajorDesignation, blank=False, null=True, on_delete=models.CASCADE, verbose_name = "Major Designation", help_text='Major designation of the user') 
    desig_name          = models.CharField(max_length = 100, blank=False, null=False, verbose_name = "Designation", help_text='Designation of the user', default='')
    desig_description   = models.CharField(max_length = 500, blank=True, null=True, verbose_name = "Details", help_text='Details about the designation and the general responsibility of this designation', default='')

    def __str__(self):
        return f'{self.desig_name} [{self.desig_maj}]'

    class Meta:
        verbose_name = '004_Designation'
        verbose_name_plural = '004_Designations'
        unique_together = ('desig_maj', 'desig_name',)

class Division(models.Model):
    div_code          = models.PositiveIntegerField(blank=False, null=False, verbose_name='Division ID', help_text="Division id", default=0, unique=True)
    div_name          = models.CharField(max_length = 150, blank=False, null=False, verbose_name = "Division Name", help_text='Name of the division', default='', unique=True)
    div_description   = models.CharField(max_length = 500, blank=True, null=True, verbose_name = "About the Division", help_text='Some details about the division', default='')
    
    def __str__(self):
        return f'{self.div_name}'
    
    class Meta:
        verbose_name = '002_Division'
        verbose_name_plural = '002_Divisions'

class Section(models.Model):
    sec_code          = models.PositiveIntegerField(blank=False, null=False, verbose_name='Section ID', help_text="Section id", default=0, unique=True)
    division          = models.ForeignKey(Division, blank=False, null=False, on_delete=models.CASCADE, verbose_name = "Division", help_text='Division of the user')                
    sec_name          = models.CharField(max_length = 150, blank=False, null=False, verbose_name = "Section Name", help_text='Name of the Section', default='', unique=True)
    sec_head          = models.ForeignKey(CustomUser, blank=True, null=True, on_delete=models.DO_NOTHING, verbose_name = "Section Head", help_text='Head of the Section') 
    sec_in_charge     = models.ForeignKey(CustomUser, blank=True, null=True, on_delete=models.DO_NOTHING, verbose_name = "Section In Charge", help_text='In charge of the Section',related_name='incharge') 
    sec_description   = models.CharField(max_length = 500, blank=True, null=True, verbose_name = "About the Section", help_text='Some details about the Section', default='')
    
    def __str__(self):
        return f'{self.sec_name}'
    
    class Meta:
        verbose_name = '006_Section'
        verbose_name_plural = '006_Sections'

class Profile(models.Model):
    user        = models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    first_name  = models.CharField(max_length = 50, blank=False, verbose_name = "First Name", help_text='Enter first name', default='')
    middle_name = models.CharField(max_length = 50, blank=True , verbose_name = "Middle Name", help_text='Enter middle name')
    last_name   = models.CharField(max_length = 50, blank=True , verbose_name = "Last Name", help_text='Enter last name')
    gender      = models.ForeignKey(Gender, on_delete=models.CASCADE, blank=False, null=True, verbose_name = "Gender", help_text='Select Gender')
    dob			= models.DateField(blank=True, null=True,verbose_name = "Date of Birth", help_text='Enter the date of birth',)
    designation = models.ForeignKey(Designation, blank=False, null=True, on_delete=models.CASCADE, verbose_name = "Designation", help_text='Select Designation')
    section     = models.ForeignKey(Section,  blank=False, null=True, on_delete=models.CASCADE, verbose_name = "Section", help_text='Select Section')
    mobile		= models.CharField(max_length = 15, blank=False, null=True, verbose_name = "Mobile Number", help_text='Enter mobile number', unique=True)
    is_mob_vis  = models.BooleanField(verbose_name = "Seen by All", help_text='Is this mobile number is visible to all?', default=True)   
    reg_date    = models.DateTimeField(blank=False, null=False, verbose_name = "Registration Date", help_text="The date and time of the registration", default=timezone.now,)
    act_link_send_time = models.DateTimeField(blank=True, null=True, verbose_name = "Activation Link Timestamp", help_text="Timestamp of the last send activation Link")
    act_date    = models.DateTimeField(blank=True, null=True,  verbose_name = "Activation Date", help_text="The date and time of the account activation")
    image       = models.ImageField(upload_to = path_and_rename, verbose_name = "Profile Image", help_text='Select profile image', default='profile_images/unknown.jpg')
    history    	= HistoricalRecords()
	
    def __str__(self):
        return f'{self.first_name} {self.middle_name} {self.last_name} [{self.designation}]'
    
    def get_name(self):
        return f'{self.first_name} {self.middle_name} {self.last_name}'
            
    

    @property
    def _history_user(self):
        return self.updated_by

    @_history_user.setter
    def _history_user(self, value):
        self.updated_by = value

    def is_hod(self):
        depts = Section.objects.all()
        for dept in depts:
            if dept.sec_hod == self.user:
                return True

        return False  
    
class FlowSequence(models.Model):
    seq_code = models.PositiveIntegerField(null=True, blank=True, verbose_name='Sequence Code', help_text="Unique code for the sequence", default=1, unique=True)
    seq_name = models.CharField(max_length = 50, blank=False, null=False, verbose_name = "Node name", help_text='Node name', default='', unique=True)
    node_1   = models.ForeignKey(Section, on_delete=models.CASCADE, blank=False, null=False, verbose_name = "Node 1", help_text='Select first node', related_name='node_1')
    node_2   = models.ForeignKey(Section, on_delete=models.CASCADE, blank=True, null=True, verbose_name = "Node 2", help_text='Select second node', related_name='node_2')
    node_3   = models.ForeignKey(Section, on_delete=models.CASCADE, blank=True, null=True, verbose_name = "Node 3", help_text='Select third node', related_name='node_3')
    node_4   = models.ForeignKey(Section, on_delete=models.CASCADE, blank=True, null=True, verbose_name = "Node 4", help_text='Select fourth node', related_name='node_4')
    node_5   = models.ForeignKey(Section, on_delete=models.CASCADE, blank=True, null=True, verbose_name = "Node 5", help_text='Select fifth node', related_name='node_5')
    
    seq_flow = models.PositiveIntegerField(null=True, blank=True, verbose_name='Document Processing Code', help_text="Auto-calculated sequence ordering for document movement.", default=0, unique=True)
    
    def save(self, *args, **kwargs):
        self.seq_flow = self.node_1.sec_code
        
        if self.node_2:
            self.seq_flow = (self.node_2.sec_code * 10) + self.seq_flow 

        if self.node_3:
            self.seq_flow = (self.node_3.sec_code * 100) + self.seq_flow 

        if self.node_4:
            self.seq_flow = (self.node_4.sec_code * 1000) + self.seq_flow

        if self.node_5:                                                                                                                                                                                                                                                 
            self.seq_flow = (self.node_5.sec_code * 10000) + self.seq_flow 

        super(FlowSequence, self).save(*args, **kwargs)
    
    class Meta:
        verbose_name = '007_Flow Sequence'
        verbose_name_plural = '007_Flow Sequences'
        ordering = ['seq_code']
    
    def __str__(self):
        return f'{self.seq_name}'
    
    def get_flow_sequence(self):
        nodes = []
        if self.node_1:
            nodes.append(self.node_1)
        if self.node_2:
            nodes.append(self.node_2)
        if self.node_3:
            nodes.append(self.node_3)
        if self.node_4:
            nodes.append(self.node_4)
        if self.node_5:
            nodes.append(self.node_5)
        
        return " <=> ".join([str(node) for node in nodes])