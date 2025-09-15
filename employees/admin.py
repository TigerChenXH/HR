from django.contrib import admin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    """员工管理后台"""
    list_display = ['employee_id', 'name', 'department', 'position', 'status', 'hire_date', 'is_active']
    list_filter = ['department', 'status', 'gender', 'is_active', 'hire_date']
    search_fields = ['employee_id', 'name', 'phone', 'email', 'id_card']
    list_editable = ['is_active']
    ordering = ['employee_id']
    date_hierarchy = 'hire_date'
    
    fieldsets = (
        ('基本信息', {
            'fields': ('user', 'employee_id', 'name', 'gender', 'birth_date', 'avatar')
        }),
        ('联系信息', {
            'fields': ('phone', 'email', 'id_card', 'address')
        }),
        ('工作信息', {
            'fields': ('department', 'position', 'hire_date', 'status', 'salary')
        }),
        ('紧急联系人', {
            'fields': ('emergency_contact', 'emergency_phone')
        }),
        ('系统信息', {
            'fields': ('is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')
    
    actions = ['activate_employees', 'deactivate_employees']
    
    def activate_employees(self, request, queryset):
        """批量激活员工"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'成功激活 {updated} 名员工')
    activate_employees.short_description = '激活选中的员工'
    
    def deactivate_employees(self, request, queryset):
        """批量停用员工"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'成功停用 {updated} 名员工')
    deactivate_employees.short_description = '停用选中的员工'
