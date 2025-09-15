from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .models import Department
from .forms import DepartmentForm


@login_required
def department_list(request):
    """部门列表"""
    search = request.GET.get('search', '')
    departments = Department.objects.filter(is_active=True)
    
    if search:
        departments = departments.filter(
            Q(name__icontains=search) | 
            Q(code__icontains=search) |
            Q(description__icontains=search)
        )
    
    # 构建树形结构
    root_departments = departments.filter(parent=None)
    
    context = {
        'departments': root_departments,
        'search': search,
    }
    return render(request, 'departments/list.html', context)


@login_required
def department_detail(request, pk):
    """部门详情"""
    department = get_object_or_404(Department, pk=pk)
    children = department.children.filter(is_active=True)
    
    context = {
        'department': department,
        'children': children,
        'employee_count': department.get_employee_count(),
    }
    return render(request, 'departments/detail.html', context)


@login_required
def department_create(request):
    """创建部门"""
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '部门创建成功！')
            return redirect('departments:list')
    else:
        form = DepartmentForm()
    
    context = {'form': form, 'title': '创建部门'}
    return render(request, 'departments/form.html', context)


@login_required
def department_edit(request, pk):
    """编辑部门"""
    department = get_object_or_404(Department, pk=pk)
    
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, '部门更新成功！')
            return redirect('departments:detail', pk=department.pk)
    else:
        form = DepartmentForm(instance=department)
    
    context = {'form': form, 'title': '编辑部门', 'department': department}
    return render(request, 'departments/form.html', context)


@login_required
def department_delete(request, pk):
    """删除部门"""
    department = get_object_or_404(Department, pk=pk)
    
    if request.method == 'POST':
        # 检查是否有子部门
        if department.children.filter(is_active=True).exists():
            messages.error(request, '该部门下还有子部门，无法删除！')
            return redirect('departments:detail', pk=department.pk)
        
        # 检查是否有员工
        if department.get_employee_count() > 0:
            messages.error(request, '该部门下还有员工，无法删除！')
            return redirect('departments:detail', pk=department.pk)
        
        department.is_active = False
        department.save()
        messages.success(request, '部门删除成功！')
        return redirect('departments:list')
    
    context = {'department': department}
    return render(request, 'departments/delete.html', context)


@login_required
def department_tree_data(request):
    """获取部门树形数据（用于图表展示）"""
    def build_tree(departments):
        tree = []
        for dept in departments:
            node = {
                'name': dept.name,
                'value': dept.get_employee_count(),
                'children': build_tree(dept.children.filter(is_active=True))
            }
            tree.append(node)
        return tree
    
    root_departments = Department.objects.filter(parent=None, is_active=True)
    tree_data = build_tree(root_departments)
    
    return JsonResponse({'data': tree_data})
