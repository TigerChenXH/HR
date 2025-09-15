from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from django.contrib.auth.models import User
from django.core.paginator import Paginator
import openpyxl
from openpyxl.styles import Font, Alignment
from io import BytesIO
from .models import Employee
from .forms import EmployeeForm, EmployeeImportForm
from departments.models import Department


@login_required
def employee_list(request):
    """员工列表"""
    search = request.GET.get('search', '')
    department_id = request.GET.get('department', '')
    status = request.GET.get('status', '')
    
    employees = Employee.objects.filter(is_active=True).select_related('department', 'user')
    
    if search:
        employees = employees.filter(
            Q(name__icontains=search) |
            Q(employee_id__icontains=search) |
            Q(phone__icontains=search) |
            Q(email__icontains=search) |
            Q(position__icontains=search)
        )
    
    if department_id:
        employees = employees.filter(department_id=department_id)
    
    if status:
        employees = employees.filter(status=status)
    
    # 分页
    paginator = Paginator(employees, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # 获取部门列表用于筛选
    departments = Department.objects.filter(is_active=True)
    
    context = {
        'page_obj': page_obj,
        'search': search,
        'department_id': department_id,
        'status': status,
        'departments': departments,
        'status_choices': Employee.STATUS_CHOICES,
    }
    return render(request, 'employees/list.html', context)


@login_required
def employee_detail(request, pk):
    """员工详情"""
    employee = get_object_or_404(Employee, pk=pk)
    context = {'employee': employee}
    return render(request, 'employees/detail.html', context)


@login_required
def employee_create(request):
    """创建员工"""
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f'员工 {employee.name} 创建成功！')
            return redirect('employees:detail', pk=employee.pk)
    else:
        form = EmployeeForm()
    
    context = {'form': form, 'title': '添加员工'}
    return render(request, 'employees/form.html', context)


@login_required
def employee_edit(request, pk):
    """编辑员工"""
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, f'员工 {employee.name} 信息更新成功！')
            return redirect('employees:detail', pk=employee.pk)
    else:
        form = EmployeeForm(instance=employee)
    
    context = {'form': form, 'title': '编辑员工', 'employee': employee}
    return render(request, 'employees/form.html', context)


@login_required
def employee_delete(request, pk):
    """删除员工"""
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        employee.is_active = False
        employee.user.is_active = False
        employee.save()
        employee.user.save()
        messages.success(request, f'员工 {employee.name} 已离职！')
        return redirect('employees:list')
    
    context = {'employee': employee}
    return render(request, 'employees/delete.html', context)


@login_required
def employee_export(request):
    """导出员工信息到Excel"""
    # 创建工作簿
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "员工信息"
    
    # 设置表头
    headers = [
        '员工编号', '姓名', '性别', '出生日期', '手机号码', '邮箱',
        '身份证号', '部门', '职位', '入职日期', '员工状态', '基本工资'
    ]
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    # 填充数据
    employees = Employee.objects.filter(is_active=True).select_related('department')
    for row, employee in enumerate(employees, 2):
        ws.cell(row=row, column=1, value=employee.employee_id)
        ws.cell(row=row, column=2, value=employee.name)
        ws.cell(row=row, column=3, value=employee.get_gender_display())
        ws.cell(row=row, column=4, value=employee.birth_date)
        ws.cell(row=row, column=5, value=employee.phone)
        ws.cell(row=row, column=6, value=employee.email)
        ws.cell(row=row, column=7, value=employee.id_card)
        ws.cell(row=row, column=8, value=employee.department.name)
        ws.cell(row=row, column=9, value=employee.position)
        ws.cell(row=row, column=10, value=employee.hire_date)
        ws.cell(row=row, column=11, value=employee.get_status_display())
        ws.cell(row=row, column=12, value=float(employee.salary))
    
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
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # 保存到内存
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    # 返回响应
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="员工信息.xlsx"'
    return response


@login_required
def employee_import(request):
    """导入员工信息"""
    if request.method == 'POST':
        form = EmployeeImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                file = request.FILES['file']
                wb = openpyxl.load_workbook(file)
                ws = wb.active
                
                success_count = 0
                error_messages = []
                
                # 跳过表头，从第二行开始
                for row in ws.iter_rows(min_row=2, values_only=True):
                    if not any(row):  # 跳过空行
                        continue
                    
                    try:
                        employee_id, name, gender, birth_date, phone, email, id_card, \
                        department_name, position, hire_date, status, salary = row[:12]
                        
                        # 查找部门
                        department = Department.objects.filter(name=department_name, is_active=True).first()
                        if not department:
                            error_messages.append(f"第{ws.max_row}行：部门 {department_name} 不存在")
                            continue
                        
                        # 创建用户账号
                        username = employee_id
                        if User.objects.filter(username=username).exists():
                            error_messages.append(f"第{ws.max_row}行：用户名 {username} 已存在")
                            continue
                        
                        user = User.objects.create_user(
                            username=username,
                            email=email,
                            first_name=name
                        )
                        
                        # 创建员工记录
                        Employee.objects.create(
                            user=user,
                            employee_id=employee_id,
                            name=name,
                            gender='M' if gender == '男' else 'F',
                            birth_date=birth_date,
                            phone=phone,
                            email=email,
                            id_card=id_card,
                            department=department,
                            position=position,
                            hire_date=hire_date,
                            status=status,
                            salary=salary or 0
                        )
                        
                        success_count += 1
                        
                    except Exception as e:
                        error_messages.append(f"第{ws.max_row}行：{str(e)}")
                
                if success_count > 0:
                    messages.success(request, f'成功导入 {success_count} 条员工记录')
                
                if error_messages:
                    for msg in error_messages[:10]:  # 只显示前10个错误
                        messages.error(request, msg)
                
                return redirect('employees:list')
                
            except Exception as e:
                messages.error(request, f'文件处理失败：{str(e)}')
    else:
        form = EmployeeImportForm()
    
    context = {'form': form, 'title': '导入员工信息'}
    return render(request, 'employees/import.html', context)
