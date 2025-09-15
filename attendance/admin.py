from django.contrib import admin
from .models import AttendanceRecord, LeaveType, LeaveApplication, OvertimeRecord, AttendanceSettings


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    """考勤记录管理后台"""
    list_display = ['employee', 'date', 'record_type', 'time', 'location', 'get_status', 'created_at']
    list_filter = ['record_type', 'date', 'employee__department']
    search_fields = ['employee__name', 'employee__employee_id', 'location']
    ordering = ['-date', '-time']
    date_hierarchy = 'date'
    readonly_fields = ('created_at',)
    
    def get_status(self, obj):
        """获取考勤状态"""
        if obj.record_type == 'check_in':
            return '签到'
        elif obj.record_type == 'check_out':
            return '签退'
        return obj.record_type
    get_status.short_description = '状态'


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    """请假类型管理后台"""
    list_display = ['name', 'code', 'max_days_per_year', 'need_approval', 'is_active']
    list_filter = ['need_approval', 'is_active']
    search_fields = ['name', 'code']
    list_editable = ['is_active']


@admin.register(LeaveApplication)
class LeaveApplicationAdmin(admin.ModelAdmin):
    """请假申请管理后台"""
    list_display = ['employee', 'leave_type', 'start_date', 'end_date', 'days', 'status', 'get_status_display', 'created_at']
    list_filter = ['status', 'leave_type', 'start_date', 'employee__department']
    search_fields = ['employee__name', 'employee__employee_id', 'reason']
    ordering = ['-created_at']
    date_hierarchy = 'start_date'
    readonly_fields = ('days', 'created_at')
    
    actions = ['approve_applications', 'reject_applications']
    
    def get_status_display(self, obj):
        """获取状态显示"""
        status_dict = {
            'pending': '待审批',
            'approved': '已批准',
            'rejected': '已拒绝',
            'cancelled': '已取消'
        }
        return status_dict.get(obj.status, obj.status)
    get_status_display.short_description = '状态'
    
    def approve_applications(self, request, queryset):
        """批量批准请假申请"""
        updated = queryset.filter(status='pending').update(status='approved')
        self.message_user(request, f'成功批准 {updated} 个请假申请')
    approve_applications.short_description = '批准选中的请假申请'
    
    def reject_applications(self, request, queryset):
        """批量拒绝请假申请"""
        updated = queryset.filter(status='pending').update(status='rejected')
        self.message_user(request, f'成功拒绝 {updated} 个请假申请')
    reject_applications.short_description = '拒绝选中的请假申请'


@admin.register(OvertimeRecord)
class OvertimeRecordAdmin(admin.ModelAdmin):
    """加班记录管理后台"""
    list_display = ['employee', 'date', 'start_time', 'end_time', 'hours', 'status', 'get_overtime_pay', 'created_at']
    list_filter = ['status', 'date', 'employee__department']
    search_fields = ['employee__name', 'employee__employee_id', 'reason']
    ordering = ['-date']
    date_hierarchy = 'date'
    readonly_fields = ('hours', 'created_at')
    
    actions = ['approve_overtime', 'reject_overtime']
    
    def get_overtime_pay(self, obj):
        """计算加班费"""
        if obj.hours and obj.employee.salary:
            hourly_rate = obj.employee.salary / 22 / 8  # 假设月薪/22天/8小时
            return f"¥{obj.hours * hourly_rate * 1.5:.2f}"
        return "未计算"
    get_overtime_pay.short_description = '加班费'
    
    def approve_overtime(self, request, queryset):
        """批量批准加班申请"""
        updated = queryset.filter(status='pending').update(status='approved')
        self.message_user(request, f'成功批准 {updated} 个加班申请')
    approve_overtime.short_description = '批准选中的加班申请'
    
    def reject_overtime(self, request, queryset):
        """批量拒绝加班申请"""
        updated = queryset.filter(status='pending').update(status='rejected')
        self.message_user(request, f'成功拒绝 {updated} 个加班申请')
    reject_overtime.short_description = '拒绝选中的加班申请'


@admin.register(AttendanceSettings)
class AttendanceSettingsAdmin(admin.ModelAdmin):
    """考勤设置管理后台"""
    list_display = ['work_start_time', 'work_end_time', 'late_threshold', 'early_leave_threshold', 'updated_at']
