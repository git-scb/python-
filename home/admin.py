from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import AirQuality, UserInfo


@admin.register(AirQuality)
class AirQualityAdmin(admin.ModelAdmin):
    list_display = ('city', 'date', 'airQuality', 'AQI', 'PM', 'PM10', 'rank')
    search_fields = ('city', 'date', 'airQuality')
    list_filter = ('city', 'airQuality', 'year', 'month')
    list_per_page = 20
    ordering = ('-date',)
    list_editable = ('airQuality', 'rank')
    date_hierarchy = 'date'


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_staff', 'is_active', 'created_at')
    search_fields = ('username', 'email')
    list_filter = ('is_staff', 'is_active', 'created_at')
    list_per_page = 20
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('个人信息', {'fields': ('first_name', 'last_name', 'email', 'avatar')}),
        ('权限', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('重要日期', {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'email', 'is_staff', 'is_active'),
        }),
    )


admin.site.register(UserInfo, CustomUserAdmin)
