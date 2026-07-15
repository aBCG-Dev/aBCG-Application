from django import forms
from django.db.models import Q
from django.contrib import admin
from django.utils.html import format_html
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, Gender, Section, Designation, MajorDesignation, Profile, FlowSequence, Division

# This class append profile information after user information 
class ProfileInline(admin.StackedInline):
    model               = Profile
    can_delete          = False
    verbose_name_plural = 'Profile'
    fk_name             = 'user'

class CustomUserAdmin(UserAdmin):
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2'),
        }),
    )

    fieldsets           = (
			                (None, {'fields': ('email', 'password')}),
			                ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
			                ('Important dates', {'fields': ('last_login', 'date_joined')}),
			              )
    
    list_display        = ( 'id','name','designation','section','email','is_active','is_staff','is_superuser','reg_date','last_login')  #'hod',
    search_fields       = ('id','profile__first_name','profile__middle_name','profile__last_name','email')
    list_display_links  = ['id','name','email']
    ordering            = ('id',)
    #readonly_fields     = ('hod', )

    inlines             = (ProfileInline, )
  
    @admin.display(ordering='profile__first_name', description='Name')
    def name(self, user):
        return f'{user.profile.first_name} {user.profile.middle_name} {user.profile.last_name}'.strip()

    @admin.display(ordering='profile__designation__desig_name', description='Designation')
    def designation(self, user):
        return user.profile.designation

    @admin.display(ordering='profile__section__sec_name', description='Section')
    def section(self, user):
        return user.profile.section
    
    @admin.display(ordering='profile__section__sec_name', description='Reg. Date')
    def reg_date(self, user):
        return user.profile.reg_date
    
    '''
    def hod(self, user):
        yes_icon = '<img src="/static/admin/img/icon-yes.svg" alt="True">'
        no_icon = '<img src="/static/admin/img/icon-no.svg" alt="False">'
        if user.profile.is_hod:
            return format_html(f'<a href="#">{yes_icon}</a>')
        else:
            return format_html(f'<a href="#">{no_icon}</a>')
    '''
        
    def get_fieldsets(self, request, obj=None):
        if not obj:
            return self.add_fieldsets

        if request.user.is_superuser:
            perm_fields = ('is_active', 'is_staff', 'is_superuser',
                           ('groups'), 'user_permissions')
            imp_dates   = ('last_login', 'date_joined')
            return [(None, {'fields': ('email', 'password')}),
                    (('Permissions'), {'fields': perm_fields}),
                    (('Important dates'), {'fields': imp_dates})
                   ]
        else:
            perm_fields = ('is_active','is_staff','groups')
            imp_dates   = ('last_login', 'date_joined')
            return [(None, {'fields': ('email', 'password')}),
                    (('Permissions'), {'fields': perm_fields}),
                    (('Important dates'), {'fields': imp_dates})
                   ]

class CustomMajorDesignation(admin.ModelAdmin):
    list_display        = ('maj_desig_id','maj_desig_name','maj_desig_description')
    list_display_links  = ['maj_desig_id','maj_desig_name']
    search_fields       = ['maj_desig_id', 'maj_desig_name', 'desig_description']
    ordering            = ('maj_desig_id',)


class CustomDesignation(admin.ModelAdmin):
    list_display        = ('desig_id','desig_name','desig_maj','desig_description')
    list_display_links  = ['desig_id','desig_name']
    search_fields       = ['desig_id', 'desig_name', 'desig_description']
    ordering            = ('desig_id',)

class CustomSection(admin.ModelAdmin):
    list_display        = ('sec_code','sec_name','sec_head','sec_in_charge','sec_description')
    list_display_links  = ['sec_code','sec_name']
    search_fields       = ['sec_code','sec_name', 'sec_description','sec_hod__profile__first_name','sec_hod__profile__middle_name','sec_hod__profile__last_name',]
    ordering            = ('sec_code',)
    readonly_fields     = ('sec_code', )

    

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Section, CustomSection)
admin.site.register(MajorDesignation, CustomMajorDesignation)
admin.site.register(Designation,CustomDesignation)

admin.site.register(Gender)
#admin.site.register(PermissionNode)
admin.site.register(FlowSequence)
admin.site.register(Division)

