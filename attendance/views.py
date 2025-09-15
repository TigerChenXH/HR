from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.utils import timezone
from django.core.paginator import Paginator
from datetime import datetime, date, timedelta
from .models import AttendanceRecord, LeaveApplication, OvertimeRecord, LeaveType, AttendanceSettings
from .forms import LeaveApplicationForm, OvertimeRecordForm, AttendanceRecordForm
from employees.models import Employee


@login_required
def attendance_dashboard(request):
    """考勤仪表板"""
    today = date.today()
    try:
        employee = Employee.objects.get(user=request.user)
    except Employee.DoesNotExist:
        messages.error(request, '您的账户尚未关联员工信息，请联系管理员')
        return redirect('employees:list')
    
    # 今日考勤记录
    today_records = AttendanceRecord.objects.filter(
        employee=employee, 
        date=today
    ).order_by('time')
    
    # 本月统计
    month_start = today.replace(day=1)
    month_records = AttendanceRecord.objects.filter(
        employee=employee,
        date__gte=month_start,
        date__lte=today
    )
    
    # 统计本月出勤天数
    work_days = month_records.values('date').distinct().count()
    
    # 待审批的请假和加班
    pending_leaves = LeaveApplication.objects.filter(
        employee=employee,
        status='pending'
    ).count()
    
    pending_overtimes = OvertimeRecord.objects.filter(
        employee=employee,
        status='pending'
    ).count()
    
    context = {
        'employee': employee,
        'today_records': today_records,
        'work_days': work_days,
        'pending_leaves': pending_leaves,
        'pending_overtimes': pending_overtimes,
    }
    return render(request, 'attendance/dashboard.html', context)


@login_required
def check_in_out(request):
    """签到签退"""
    if request.method == 'POST':
        form = AttendanceRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.employee = get_object_or_404(Employee, user=request.user)
            record.date = date.today()
            record.time = timezone.now().time()
            record.ip_address = request.META.get('REMOTE_ADDR')
            record.save()
            
            messages.success(request, f'{record.get_record_type_display()}成功！')
            return redirect('attendance:dashboard')
    else:
        form = AttendanceRecordForm()
    
    # 检查今日是否已有记录
    employee = get_object_or_404(Employee, user=request.user)
    today_records = AttendanceRecord.objects.filter(
        employee=employee,
        date=date.today()
    ).order_by('time')
    
    context = {
        'form': form,
        'today_records': today_records,
    }
    return render(request, 'attendance/check_in_out.html', context)


@login_required
def attendance_records(request):
    """考勤记录列表"""
    employee = get_object_or_404(Employee, user=request.user)
    
    # 筛选条件
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    records = AttendanceRecord.objects.filter(employee=employee)
    
    if start_date:
        records = records.filter(date__gte=start_date)
    if end_date:
        records = records.filter(date__lte=end_date)
    
    # 分页
    paginator = Paginator(records, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'attendance/records.html', context)


@login_required
def leave_application_list(request):
    """请假申请列表"""
    employee = get_object_or_404(Employee, user=request.user)
    applications = LeaveApplication.objects.filter(employee=employee)
    
    # 分页
    paginator = Paginator(applications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {'page_obj': page_obj}
    return render(request, 'attendance/leave_list.html', context)


@login_required
def leave_application_create(request):
    """创建请假申请"""
    if request.method == 'POST':
        form = LeaveApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.employee = get_object_or_404(Employee, user=request.user)
            application.save()
            messages.success(request, '请假申请提交成功！')
            return redirect('attendance:leave_list')
    else:
        form = LeaveApplicationForm()
    
    context = {'form': form, 'title': '申请请假'}
    return render(request, 'attendance/leave_form.html', context)


@login_required
def leave_application_detail(request, pk):
    """请假申请详情"""
    application = get_object_or_404(LeaveApplication, pk=pk)
    
    # 检查权限
    if application.employee.user != request.user and not request.user.is_staff:
        messages.error(request, '您没有权限查看此申请')
        return redirect('attendance:leave_list')
    
    context = {'application': application}
    return render(request, 'attendance/leave_detail.html', context)


@login_required
def overtime_record_list(request):
    """加班记录列表"""
    employee = get_object_or_404(Employee, user=request.user)
    records = OvertimeRecord.objects.filter(employee=employee)
    
    # 分页
    paginator = Paginator(records, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {'page_obj': page_obj}
    return render(request, 'attendance/overtime_list.html', context)


@login_required
def overtime_record_create(request):
    """创建加班记录"""
    if request.method == 'POST':
        form = OvertimeRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.employee = get_object_or_404(Employee, user=request.user)
            record.save()
            messages.success(request, '加班申请提交成功！')
            return redirect('attendance:overtime_list')
    else:
        form = OvertimeRecordForm()
    
    context = {'form': form, 'title': '申请加班'}
    return render(request, 'attendance/overtime_form.html', context)


@login_required
def overtime_record_detail(request, pk):
    """加班记录详情"""
    record = get_object_or_404(OvertimeRecord, pk=pk)
    
    # 检查权限
    if record.employee.user != request.user and not request.user.is_staff:
        messages.error(request, '您没有权限查看此记录')
        return redirect('attendance:overtime_list')
    
    context = {'record': record}
    return render(request, 'attendance/overtime_detail.html', context)


@login_required
def attendance_statistics(request):
    """考勤统计"""
    # 只有管理员可以查看统计
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('attendance:dashboard')
    
    # 获取统计数据
    today = date.today()
    month_start = today.replace(day=1)
    
    # 本月考勤统计
    monthly_stats = AttendanceRecord.objects.filter(
        date__gte=month_start,
        date__lte=today
    ).values('employee__name', 'employee__department__name').annotate(
        check_in_count=Count('id', filter=Q(record_type='check_in')),
        check_out_count=Count('id', filter=Q(record_type='check_out'))
    )
    
    # 请假统计
    leave_stats = LeaveApplication.objects.filter(
        start_date__gte=month_start,
        status='approved'
    ).values('leave_type__name').annotate(
        count=Count('id'),
        total_days=Count('days')
    )
    
    context = {
        'monthly_stats': monthly_stats,
        'leave_stats': leave_stats,
    }
    return render(request, 'attendance/statistics.html', context)


@login_required
def attendance_chart_data(request):
    """获取考勤图表数据"""
    # 最近7天的考勤数据
    end_date = date.today()
    start_date = end_date - timedelta(days=6)
    
    dates = []
    check_in_counts = []
    check_out_counts = []
    
    for i in range(7):
        current_date = start_date + timedelta(days=i)
        dates.append(current_date.strftime('%m-%d'))
        
        check_in_count = AttendanceRecord.objects.filter(
            date=current_date,
            record_type='check_in'
        ).count()
        
        check_out_count = AttendanceRecord.objects.filter(
            date=current_date,
            record_type='check_out'
        ).count()
        
        check_in_counts.append(check_in_count)
        check_out_counts.append(check_out_count)
    
    data = {
        'dates': dates,
        'check_in_counts': check_in_counts,
        'check_out_counts': check_out_counts,
    }
    
    return JsonResponse(data)
