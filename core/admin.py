from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, FeeStructure, Payment, Application, Document, Certificate

# Custom UserAdmin
class UserAdmin(BaseUserAdmin):
    model = User
    list_display = ('username', 'email', 'role', 'category', 'is_staff', 'is_active')
    list_filter = ('role', 'category', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {'fields': ('role', 'category', 'is_staff', 'is_active', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'role', 'category', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    search_fields = ('username', 'email')
    ordering = ('username',)

# Register models
admin.site.register(User, UserAdmin)
admin.site.register(FeeStructure)
admin.site.register(Payment)
admin.site.register(Application)
admin.site.register(Document)
admin.site.register(Certificate)
