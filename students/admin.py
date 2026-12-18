from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .forms import AdminUserCreationForm
from .models import Student


class ApplicationUserAdmin(UserAdmin):
    add_form = AdminUserCreationForm
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('username', 'email', 'password1', 'password2'),
            },
        ),
    )


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'student_name',
        'roll_number',
        'email',
        'department',
        'year',
        'course',
        'phone_number',
    )
    search_fields = ('student_name', 'roll_number', 'email')
    list_filter = ('department', 'year')
    ordering = ('student_name',)


admin.site.unregister(User)
admin.site.register(User, ApplicationUserAdmin)
