from django.contrib import admin
from .models import SalaryStructure, SalaryRecord, SalaryPayment, TaxSettings


@admin.register(SalaryStructure)
class SalaryStructureAdmin(admin.ModelAdmin):
    """薪资结构管理后台"""
    list_display = ['name', 'basic_salary', 'get_total_allowances', 'performance_bonus_rate', 'overtime_rate', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    list_editable = ['is_active']
    ordering = ['name']
    
    def get_total_allowances(self, obj):
        """计算总津贴"""
        return obj.housing_allowance + obj.transport_allowance + obj.meal_allowance + obj.communication_allowance
    get_total_allowances.short_description = '总津贴'
    get_total_allowances.admin_order_field = 'housing_allowance'


@admin.register(SalaryRecord)
class SalaryRecordAdmin(admin.ModelAdmin):
    """薪资记录管理后台"""
    list_display = ['employee', 'year', 'month', 'gross_salary', 'net_salary', 'status', 'created_at']
    list_filter = ['status', 'year', 'month', 'employee__department']
    search_fields = ['employee__name', 'employee__employee_id']
    ordering = ['-year', '-month', 'employee__employee_id']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('基本信息', {
            'fields': ('employee', 'year', 'month', 'salary_structure', 'status')
        }),
        ('薪资构成', {
            'fields': ('basic_salary', 'housing_allowance', 'transport_allowance', 
                      'meal_allowance', 'communication_allowance')
        }),
        ('奖金和加班', {
            'fields': ('performance_bonus', 'overtime_pay', 'other_bonus', 'overtime_hours')
        }),
        ('扣除项', {
            'fields': ('social_insurance', 'housing_fund', 'income_tax', 'other_deduction')
        }),
        ('统计信息', {
            'fields': ('gross_salary', 'net_salary', 'work_days', 'actual_work_days')
        }),
        ('其他', {
            'fields': ('remark',)
        }),
    )
    readonly_fields = ('gross_salary', 'net_salary', 'income_tax', 'created_at', 'updated_at')
    
    def save_model(self, request, obj, form, change):
        """保存时自动计算薪资"""
        obj.calculate_salary()
        super().save_model(request, obj, form, change)


@admin.register(SalaryPayment)
class SalaryPaymentAdmin(admin.ModelAdmin):
    """薪资发放记录管理后台"""
    list_display = ['get_employee_name', 'get_salary_amount', 'payment_date', 'payment_method', 'payment_reference', 'created_at']
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['salary_record__employee__name', 'payment_reference']
    ordering = ['-payment_date']
    date_hierarchy = 'payment_date'
    
    def get_employee_name(self, obj):
        """获取员工姓名"""
        return obj.salary_record.employee.name
    get_employee_name.short_description = '员工姓名'
    get_employee_name.admin_order_field = 'salary_record__employee__name'
    
    def get_salary_amount(self, obj):
        """获取薪资金额"""
        return f"¥{obj.salary_record.net_salary:,.2f}"
    get_salary_amount.short_description = '实发薪资'
    get_salary_amount.admin_order_field = 'salary_record__net_salary'


@admin.register(TaxSettings)
class TaxSettingsAdmin(admin.ModelAdmin):
    """个税设置管理后台"""
    list_display = ['threshold', 'social_insurance_rate', 'housing_fund_rate', 'is_active', 'updated_at']
    list_filter = ['is_active']
