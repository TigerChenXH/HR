from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Sum, Count
from django.core.paginator import Paginator
from datetime import date, datetime
from decimal import Decimal
import openpyxl
from openpyxl.styles import Font, Alignment
from io import BytesIO
from .models import SalaryRecord, SalaryStructure, SalaryPayment, TaxSettings
from .forms import SalaryRecordForm, SalaryStructureForm, SalaryPaymentForm
from employees.models import Employee
from attendance.models import OvertimeRecord


@login_required
def salary_dashboard(request):
    """薪资仪表板"""
    try:
        employee = Employee.objects.get(user=request.user)
    except Employee.DoesNotExist:
        messages.error(request, '您的账户尚未关联员工信息，请联系管理员')
        return redirect('employees:list')
    
    # 获取最近的薪资记录
    recent_records = SalaryRecord.objects.filter(employee=employee).order_by('-year', '-month')[:6]
    
    # 本年度薪资统计
    current_year = date.today().year
    yearly_records = SalaryRecord.objects.filter(
        employee=employee,
        year=current_year,
        status__in=['approved', 'paid']
    )
    
    total_gross = yearly_records.aggregate(total=Sum('gross_salary'))['total'] or 0
    total_net = yearly_records.aggregate(total=Sum('net_salary'))['total'] or 0
    total_tax = yearly_records.aggregate(total=Sum('income_tax'))['total'] or 0
    
    context = {
        'employee': employee,
        'recent_records': recent_records,
        'total_gross': total_gross,
        'total_net': total_net,
        'total_tax': total_tax,
        'current_year': current_year,
    }
    return render(request, 'salary/dashboard.html', context)


@login_required
def salary_record_list(request):
    """薪资记录列表"""
    if request.user.is_staff:
        # 管理员可以查看所有记录
        records = SalaryRecord.objects.all().select_related('employee', 'salary_structure')
        
        # 筛选条件
        employee_id = request.GET.get('employee')
        year = request.GET.get('year')
        month = request.GET.get('month')
        status = request.GET.get('status')
        
        if employee_id:
            records = records.filter(employee_id=employee_id)
        if year:
            records = records.filter(year=year)
        if month:
            records = records.filter(month=month)
        if status:
            records = records.filter(status=status)
            
        employees = Employee.objects.filter(is_active=True)
    else:
        # 普通员工只能查看自己的记录
        employee = get_object_or_404(Employee, user=request.user)
        records = SalaryRecord.objects.filter(employee=employee)
        employees = None
    
    # 分页
    paginator = Paginator(records, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'employees': employees,
        'years': range(2020, date.today().year + 2),
        'months': range(1, 13),
        'status_choices': SalaryRecord.STATUS_CHOICES,
    }
    return render(request, 'salary/record_list.html', context)


@login_required
def salary_record_detail(request, pk):
    """薪资记录详情"""
    record = get_object_or_404(SalaryRecord, pk=pk)
    
    # 权限检查
    if not request.user.is_staff and record.employee.user != request.user:
        messages.error(request, '您没有权限查看此记录')
        return redirect('salary:record_list')
    
    context = {'record': record}
    return render(request, 'salary/record_detail.html', context)


@login_required
def salary_record_create(request):
    """创建薪资记录"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('salary:dashboard')
    
    if request.method == 'POST':
        form = SalaryRecordForm(request.POST)
        if form.is_valid():
            record = form.save()
            record.calculate_salary()
            record.save()
            messages.success(request, '薪资记录创建成功！')
            return redirect('salary:record_detail', pk=record.pk)
    else:
        form = SalaryRecordForm()
    
    context = {'form': form, 'title': '创建薪资记录'}
    return render(request, 'salary/record_form.html', context)


@login_required
def salary_record_edit(request, pk):
    """编辑薪资记录"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('salary:dashboard')
    
    record = get_object_or_404(SalaryRecord, pk=pk)
    
    if request.method == 'POST':
        form = SalaryRecordForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            record.calculate_salary()
            record.save()
            messages.success(request, '薪资记录更新成功！')
            return redirect('salary:record_detail', pk=record.pk)
    else:
        form = SalaryRecordForm(instance=record)
    
    context = {'form': form, 'title': '编辑薪资记录', 'record': record}
    return render(request, 'salary/record_form.html', context)


@login_required
def salary_record_calculate(request, pk):
    """重新计算薪资"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('salary:dashboard')
    
    record = get_object_or_404(SalaryRecord, pk=pk)
    
    if request.method == 'POST':
        # 获取加班时间
        overtime_records = OvertimeRecord.objects.filter(
            employee=record.employee,
            date__year=record.year,
            date__month=record.month,
            status='approved'
        )
        
        total_overtime_hours = sum(r.hours for r in overtime_records)
        record.overtime_hours = total_overtime_hours
        
        # 计算加班费
        if total_overtime_hours > 0:
            hourly_rate = record.basic_salary / Decimal('22') / Decimal('8')  # 假设22个工作日，每日8小时
            record.overtime_pay = hourly_rate * Decimal(str(total_overtime_hours)) * record.salary_structure.overtime_rate
        
        record.calculate_salary()
        record.save()
        
        messages.success(request, '薪资重新计算完成！')
        return redirect('salary:record_detail', pk=record.pk)
    
    context = {'record': record}
    return render(request, 'salary/record_calculate.html', context)


@login_required
def salary_structure_list(request):
    """薪资结构列表"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('salary:dashboard')
    
    structures = SalaryStructure.objects.filter(is_active=True)
    context = {'structures': structures}
    return render(request, 'salary/structure_list.html', context)


@login_required
def salary_structure_create(request):
    """创建薪资结构"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('salary:dashboard')
    
    if request.method == 'POST':
        form = SalaryStructureForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '薪资结构创建成功！')
            return redirect('salary:structure_list')
    else:
        form = SalaryStructureForm()
    
    context = {'form': form, 'title': '创建薪资结构'}
    return render(request, 'salary/structure_form.html', context)


@login_required
def salary_structure_edit(request, pk):
    """编辑薪资结构"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('salary:dashboard')
    
    structure = get_object_or_404(SalaryStructure, pk=pk)
    
    if request.method == 'POST':
        form = SalaryStructureForm(request.POST, instance=structure)
        if form.is_valid():
            form.save()
            messages.success(request, '薪资结构更新成功！')
            return redirect('salary:structure_list')
    else:
        form = SalaryStructureForm(instance=structure)
    
    context = {'form': form, 'title': '编辑薪资结构', 'structure': structure}
    return render(request, 'salary/structure_form.html', context)


@login_required
def salary_structure_detail(request, pk):
    """薪资结构详情"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('salary:dashboard')
    
    structure = get_object_or_404(SalaryStructure, pk=pk)
    records = SalaryRecord.objects.filter(salary_structure=structure).select_related('employee')[:10]
    
    context = {
        'structure': structure,
        'records': records,
    }
    return render(request, 'salary/structure_detail.html', context)


@login_required
def salary_payment_create(request, record_id):
    """创建薪资发放记录"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('salary:dashboard')
    
    record = get_object_or_404(SalaryRecord, pk=record_id)
    
    if record.status != 'approved':
        messages.error(request, '只有已审批的薪资记录才能发放')
        return redirect('salary:record_detail', pk=record.pk)
    
    if hasattr(record, 'salarypayment'):
        messages.error(request, '该薪资记录已经发放')
        return redirect('salary:record_detail', pk=record.pk)
    
    if request.method == 'POST':
        form = SalaryPaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.salary_record = record
            payment.save()
            
            record.status = 'paid'
            record.save()
            
            messages.success(request, '薪资发放记录创建成功！')
            return redirect('salary:record_detail', pk=record.pk)
    else:
        form = SalaryPaymentForm()
    
    context = {'form': form, 'record': record, 'title': '发放薪资'}
    return render(request, 'salary/payment_form.html', context)


@login_required
def salary_export(request):
    """导出薪资报表"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('salary:dashboard')
    
    year = request.GET.get('year', date.today().year)
    month = request.GET.get('month')
    
    records = SalaryRecord.objects.filter(year=year)
    if month:
        records = records.filter(month=month)
    
    records = records.select_related('employee', 'salary_structure')
    
    # 创建工作簿
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"{year}年薪资报表"
    
    # 设置表头
    headers = [
        '员工编号', '姓名', '部门', '年份', '月份', '基本工资', '住房补贴',
        '交通补贴', '餐费补贴', '通讯补贴', '绩效奖金', '加班费', '其他奖金',
        '应发工资', '社保扣除', '公积金扣除', '个人所得税', '其他扣除', '实发工资'
    ]
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    # 填充数据
    for row, record in enumerate(records, 2):
        ws.cell(row=row, column=1, value=record.employee.employee_id)
        ws.cell(row=row, column=2, value=record.employee.name)
        ws.cell(row=row, column=3, value=record.employee.department.name)
        ws.cell(row=row, column=4, value=record.year)
        ws.cell(row=row, column=5, value=record.month)
        ws.cell(row=row, column=6, value=float(record.basic_salary))
        ws.cell(row=row, column=7, value=float(record.housing_allowance))
        ws.cell(row=row, column=8, value=float(record.transport_allowance))
        ws.cell(row=row, column=9, value=float(record.meal_allowance))
        ws.cell(row=row, column=10, value=float(record.communication_allowance))
        ws.cell(row=row, column=11, value=float(record.performance_bonus))
        ws.cell(row=row, column=12, value=float(record.overtime_pay))
        ws.cell(row=row, column=13, value=float(record.other_bonus))
        ws.cell(row=row, column=14, value=float(record.gross_salary))
        ws.cell(row=row, column=15, value=float(record.social_insurance))
        ws.cell(row=row, column=16, value=float(record.housing_fund))
        ws.cell(row=row, column=17, value=float(record.income_tax))
        ws.cell(row=row, column=18, value=float(record.other_deduction))
        ws.cell(row=row, column=19, value=float(record.net_salary))
    
    # 调整列宽
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 20)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # 保存到内存
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    # 返回响应
    filename = f"{year}年"
    if month:
        filename += f"{month}月"
    filename += "薪资报表.xlsx"
    
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def salary_statistics(request):
    """薪资统计"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('salary:dashboard')
    
    current_year = date.today().year
    
    # 年度薪资统计
    yearly_stats = SalaryRecord.objects.filter(
        year=current_year,
        status__in=['approved', 'paid']
    ).aggregate(
        total_gross=Sum('gross_salary'),
        total_net=Sum('net_salary'),
        total_tax=Sum('income_tax'),
        count=Count('id')
    )
    
    # 月度薪资趋势
    monthly_stats = []
    trend_labels = []
    trend_data = []
    for month in range(1, 13):
        month_data = SalaryRecord.objects.filter(
            year=current_year,
            month=month,
            status__in=['approved', 'paid']
        ).aggregate(
            total_gross=Sum('gross_salary'),
            total_net=Sum('net_salary'),
            count=Count('id')
        )
        monthly_stats.append({
            'month': month,
            'total_gross': month_data['total_gross'] or 0,
            'total_net': month_data['total_net'] or 0,
            'count': month_data['count'] or 0,
        })
        trend_labels.append(f'{month}月')
        trend_data.append(float(month_data['total_gross'] or 0))
    
    # 部门薪资分布
    from departments.models import Department
    department_stats = SalaryRecord.objects.filter(
        year=current_year,
        status__in=['approved', 'paid']
    ).values('employee__department__name').annotate(
        total_salary=Sum('gross_salary'),
        count=Count('id')
    ).order_by('-total_salary')
    
    department_labels = [stat['employee__department__name'] or '未分配' for stat in department_stats]
    department_data = [float(stat['total_salary'] or 0) for stat in department_stats]
    
    # 薪资发放状态统计
    status_stats = SalaryRecord.objects.filter(year=current_year).values('status').annotate(
        count=Count('id')
    )
    
    status_labels = []
    status_data = []
    for stat in status_stats:
        status_labels.append(dict(SalaryRecord.STATUS_CHOICES).get(stat['status'], stat['status']))
        status_data.append(stat['count'])
    
    # 总员工数和平均薪资
    total_employees = Employee.objects.filter(is_active=True).count()
    total_salary = yearly_stats['total_gross'] or 0
    avg_salary = total_salary / total_employees if total_employees > 0 else 0
    paid_count = SalaryRecord.objects.filter(
        year=current_year,
        status='paid'
    ).values('employee').distinct().count()
    
    context = {
        'yearly_stats': yearly_stats,
        'monthly_stats': monthly_stats,
        'current_year': current_year,
        'total_employees': total_employees,
        'total_salary': total_salary,
        'avg_salary': avg_salary,
        'paid_count': paid_count,
        'department_labels': department_labels,
        'department_data': department_data,
        'status_labels': status_labels,
        'status_data': status_data,
        'trend_labels': trend_labels,
        'trend_data': trend_data,
    }
    return render(request, 'salary/statistics.html', context)


@login_required
def salary_chart_data(request):
    """获取薪资图表数据"""
    current_year = date.today().year
    
    # 月度薪资数据
    months = []
    gross_amounts = []
    net_amounts = []
    
    for month in range(1, 13):
        months.append(f"{month}月")
        
        month_data = SalaryRecord.objects.filter(
            year=current_year,
            month=month,
            status__in=['approved', 'paid']
        ).aggregate(
            total_gross=Sum('gross_salary'),
            total_net=Sum('net_salary')
        )
        
        gross_amounts.append(float(month_data['total_gross'] or 0))
        net_amounts.append(float(month_data['total_net'] or 0))
    
    data = {
        'months': months,
        'gross_amounts': gross_amounts,
        'net_amounts': net_amounts,
    }
    
    return JsonResponse(data)
