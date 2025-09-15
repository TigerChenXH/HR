from django.db import models
from django.contrib.auth.models import User
from employees.models import Employee
from datetime import datetime, time


class AttendanceRecord(models.Model):
    """考勤记录模型"""
    RECORD_TYPE_CHOICES = [
        ('check_in', '签到'),
        ('check_out', '签退'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='员工')
    date = models.DateField('日期')
    record_type = models.CharField('记录类型', max_length=20, choices=RECORD_TYPE_CHOICES)
    time = models.TimeField('时间')
    location = models.CharField('打卡地点', max_length=200, blank=True)
    ip_address = models.GenericIPAddressField('IP地址', null=True, blank=True)
    remark = models.TextField('备注', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '考勤记录'
        verbose_name_plural = '考勤记录'
        ordering = ['-date', '-time']
        unique_together = ['employee', 'date', 'record_type']

    def __str__(self):
        return f"{self.employee.name} - {self.date} - {self.get_record_type_display()}"


class LeaveType(models.Model):
    """请假类型模型"""
    name = models.CharField('请假类型', max_length=50)
    code = models.CharField('类型编码', max_length=20, unique=True)
    max_days_per_year = models.IntegerField('年度最大天数', default=0, help_text='0表示无限制')
    need_approval = models.BooleanField('需要审批', default=True)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '请假类型'
        verbose_name_plural = '请假类型'
        ordering = ['code']

    def __str__(self):
        return self.name


class LeaveApplication(models.Model):
    """请假申请模型"""
    STATUS_CHOICES = [
        ('pending', '待审批'),
        ('approved', '已批准'),
        ('rejected', '已拒绝'),
        ('cancelled', '已取消'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='申请人')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE, verbose_name='请假类型')
    start_date = models.DateField('开始日期')
    end_date = models.DateField('结束日期')
    days = models.DecimalField('请假天数', max_digits=5, decimal_places=1)
    reason = models.TextField('请假原因')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                verbose_name='审批人', related_name='approved_leaves')
    approval_time = models.DateTimeField('审批时间', null=True, blank=True)
    approval_comment = models.TextField('审批意见', blank=True)
    created_at = models.DateTimeField('申请时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '请假申请'
        verbose_name_plural = '请假申请'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.name} - {self.leave_type.name} - {self.start_date} 至 {self.end_date}"


class OvertimeRecord(models.Model):
    """加班记录模型"""
    STATUS_CHOICES = [
        ('pending', '待审批'),
        ('approved', '已批准'),
        ('rejected', '已拒绝'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='员工')
    date = models.DateField('加班日期')
    start_time = models.TimeField('开始时间')
    end_time = models.TimeField('结束时间')
    hours = models.DecimalField('加班小时数', max_digits=5, decimal_places=1)
    reason = models.TextField('加班原因')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                verbose_name='审批人', related_name='approved_overtimes')
    approval_time = models.DateTimeField('审批时间', null=True, blank=True)
    approval_comment = models.TextField('审批意见', blank=True)
    created_at = models.DateTimeField('申请时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '加班记录'
        verbose_name_plural = '加班记录'
        ordering = ['-date']

    def __str__(self):
        return f"{self.employee.name} - {self.date} - {self.hours}小时"


class AttendanceSettings(models.Model):
    """考勤设置模型"""
    work_start_time = models.TimeField('上班时间', default=time(9, 0))
    work_end_time = models.TimeField('下班时间', default=time(18, 0))
    late_threshold = models.IntegerField('迟到阈值(分钟)', default=10)
    early_leave_threshold = models.IntegerField('早退阈值(分钟)', default=10)
    overtime_threshold = models.IntegerField('加班阈值(分钟)', default=30)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '考勤设置'
        verbose_name_plural = '考勤设置'

    def __str__(self):
        return f"考勤设置 - {self.work_start_time} 至 {self.work_end_time}"
