from django.contrib import admin
from .models import Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    """部门管理后台"""
    list_display = ['name', 'code', 'parent', 'manager', 'get_employee_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at', 'parent']
    search_fields = ['name', 'code', 'description']
    list_editable = ['is_active']
    ordering = ['code']
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'code', 'parent', 'manager')
        }),
        ('详细信息', {
            'fields': ('description', 'is_active')
        }),
        ('系统信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_departments', 'deactivate_departments']
    
    def get_employee_count(self, obj):
        return obj.get_employee_count()
    get_employee_count.short_description = '员工数量'
    
    def activate_departments(self, request, queryset):
        """批量激活部门"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'成功激活 {updated} 个部门')
    activate_departments.short_description = '激活选中的部门'
    
    def deactivate_departments(self, request, queryset):
        """批量停用部门"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'成功停用 {updated} 个部门')
    deactivate_departments.short_description = '停用选中的部门'
