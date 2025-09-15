#!/usr/bin/env python
"""
HR管理系统数据初始化脚本
运行方式：python manage.py shell < init_data.py
"""

import os
import sys
import django
from datetime import date, datetime, timedelta
from decimal import Decimal

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_system.settings')
django.setup()

from django.contrib.auth.models import User
from departments.models import Department
from employees.models import Employee
from attendance.models import LeaveType, AttendanceSettings
from salary.models import SalaryStructure, TaxSettings
from recruitment.models import JobPosition, Candidate

def create_superuser():
    """创建超级管理员"""
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@company.com',
            password='admin123',
            first_name='系统',
            last_name='管理员'
        )
        print("✓ 创建超级管理员: admin/admin123")

def create_departments():
    """创建部门结构"""
    # 创建总公司
    company = Department.objects.create(
        name='总公司',
        code='COMP',
        description='公司总部'
    )
    
    # 创建一级部门
    tech_dept = Department.objects.create(
        name='技术部',
        code='TECH',
        parent=company,
        description='负责技术研发和系统维护'
    )
    
    hr_dept = Department.objects.create(
        name='人力资源部',
        code='HR',
        parent=company,
        description='负责人力资源管理'
    )
    
    finance_dept = Department.objects.create(
        name='财务部',
        code='FIN',
        parent=company,
        description='负责财务管理和会计核算'
    )
    
    sales_dept = Department.objects.create(
        name='销售部',
        code='SALES',
        parent=company,
        description='负责产品销售和客户关系'
    )
    
    # 创建二级部门
    Department.objects.create(
        name='前端开发组',
        code='TECH-FE',
        parent=tech_dept,
        description='负责前端开发'
    )
    
    Department.objects.create(
        name='后端开发组',
        code='TECH-BE',
        parent=tech_dept,
        description='负责后端开发'
    )
    
    Department.objects.create(
        name='测试组',
        code='TECH-QA',
        parent=tech_dept,
        description='负责产品测试'
    )
    
    print("✓ 创建部门结构")

def create_users_and_employees():
    """创建用户和员工"""
    departments = Department.objects.all()
    
    # 员工数据
    employees_data = [
        {
            'username': 'zhangsan',
            'password': '123456',
            'employee_id': 'EMP001',
            'name': '张三',
            'gender': 'M',
            'birth_date': date(1990, 5, 15),
            'phone': '13800138001',
            'email': 'zhangsan@company.com',
            'id_card': '110101199005151234',
            'department': 'TECH',
            'position': '高级前端工程师',
            'hire_date': date(2020, 3, 1),
            'status': 'regular',
            'salary': Decimal('12000.00'),
        },
        {
            'username': 'lisi',
            'password': '123456',
            'employee_id': 'EMP002',
            'name': '李四',
            'gender': 'F',
            'birth_date': date(1992, 8, 20),
            'phone': '13800138002',
            'email': 'lisi@company.com',
            'id_card': '110101199208201234',
            'department': 'HR',
            'position': 'HR专员',
            'hire_date': date(2021, 1, 15),
            'status': 'regular',
            'salary': Decimal('8000.00'),
        },
        {
            'username': 'wangwu',
            'password': '123456',
            'employee_id': 'EMP003',
            'name': '王五',
            'gender': 'M',
            'birth_date': date(1988, 12, 10),
            'phone': '13800138003',
            'email': 'wangwu@company.com',
            'id_card': '110101198812101234',
            'department': 'TECH-BE',
            'position': '后端架构师',
            'hire_date': date(2019, 6, 1),
            'status': 'regular',
            'salary': Decimal('18000.00'),
        },
        {
            'username': 'zhaoliu',
            'password': '123456',
            'employee_id': 'EMP004',
            'name': '赵六',
            'gender': 'F',
            'birth_date': date(1995, 3, 25),
            'phone': '13800138004',
            'email': 'zhaoliu@company.com',
            'id_card': '110101199503251234',
            'department': 'FIN',
            'position': '会计',
            'hire_date': date(2022, 9, 1),
            'status': 'probation',
            'salary': Decimal('7000.00'),
        },
        {
            'username': 'sunqi',
            'password': '123456',
            'employee_id': 'EMP005',
            'name': '孙七',
            'gender': 'M',
            'birth_date': date(1987, 7, 8),
            'phone': '13800138005',
            'email': 'sunqi@company.com',
            'id_card': '110101198707081234',
            'department': 'SALES',
            'position': '销售经理',
            'hire_date': date(2018, 4, 1),
            'status': 'regular',
            'salary': Decimal('15000.00'),
        }
    ]
    
    for emp_data in employees_data:
        # 创建用户
        user = User.objects.create_user(
            username=emp_data['username'],
            password=emp_data['password'],
            email=emp_data['email'],
            first_name=emp_data['name']
        )
        
        # 获取部门
        department = Department.objects.get(code=emp_data['department'])
        
        # 创建员工
        Employee.objects.create(
            user=user,
            employee_id=emp_data['employee_id'],
            name=emp_data['name'],
            gender=emp_data['gender'],
            birth_date=emp_data['birth_date'],
            phone=emp_data['phone'],
            email=emp_data['email'],
            id_card=emp_data['id_card'],
            department=department,
            position=emp_data['position'],
            hire_date=emp_data['hire_date'],
            status=emp_data['status'],
            salary=emp_data['salary']
        )
    
    print("✓ 创建用户和员工数据")

def create_leave_types():
    """创建请假类型"""
    leave_types = [
        {'name': '年假', 'code': 'ANNUAL', 'max_days_per_year': 10},
        {'name': '病假', 'code': 'SICK', 'max_days_per_year': 30},
        {'name': '事假', 'code': 'PERSONAL', 'max_days_per_year': 0},
        {'name': '婚假', 'code': 'MARRIAGE', 'max_days_per_year': 3},
        {'name': '产假', 'code': 'MATERNITY', 'max_days_per_year': 98},
        {'name': '丧假', 'code': 'BEREAVEMENT', 'max_days_per_year': 3},
    ]
    
    for lt_data in leave_types:
        LeaveType.objects.create(**lt_data)
    
    print("✓ 创建请假类型")

def create_salary_structures():
    """创建薪资结构"""
    structures = [
        {
            'name': '初级员工薪资结构',
            'basic_salary': Decimal('6000.00'),
            'housing_allowance': Decimal('1000.00'),
            'transport_allowance': Decimal('500.00'),
            'meal_allowance': Decimal('300.00'),
            'communication_allowance': Decimal('200.00'),
            'performance_bonus_rate': Decimal('10.00'),
            'overtime_rate': Decimal('1.5'),
        },
        {
            'name': '中级员工薪资结构',
            'basic_salary': Decimal('10000.00'),
            'housing_allowance': Decimal('1500.00'),
            'transport_allowance': Decimal('800.00'),
            'meal_allowance': Decimal('500.00'),
            'communication_allowance': Decimal('300.00'),
            'performance_bonus_rate': Decimal('15.00'),
            'overtime_rate': Decimal('1.5'),
        },
        {
            'name': '高级员工薪资结构',
            'basic_salary': Decimal('15000.00'),
            'housing_allowance': Decimal('2000.00'),
            'transport_allowance': Decimal('1000.00'),
            'meal_allowance': Decimal('800.00'),
            'communication_allowance': Decimal('500.00'),
            'performance_bonus_rate': Decimal('20.00'),
            'overtime_rate': Decimal('2.0'),
        }
    ]
    
    for struct_data in structures:
        SalaryStructure.objects.create(**struct_data)
    
    print("✓ 创建薪资结构")

def create_attendance_settings():
    """创建考勤设置"""
    AttendanceSettings.objects.create(
        work_start_time=datetime.strptime('09:00', '%H:%M').time(),
        work_end_time=datetime.strptime('18:00', '%H:%M').time(),
        late_threshold=10,
        early_leave_threshold=10,
        overtime_threshold=30
    )
    print("✓ 创建考勤设置")

def create_tax_settings():
    """创建个税设置"""
    TaxSettings.objects.create(
        threshold=Decimal('5000.00'),
        social_insurance_rate=Decimal('10.5'),
        housing_fund_rate=Decimal('12.0')
    )
    print("✓ 创建个税设置")

def create_job_positions():
    """创建招聘职位"""
    tech_dept = Department.objects.get(code='TECH')
    hr_dept = Department.objects.get(code='HR')
    
    positions = [
        {
            'title': 'Python后端工程师',
            'department': tech_dept,
            'description': '负责后端系统开发和维护，使用Python/Django技术栈',
            'requirements': '3年以上Python开发经验，熟悉Django框架，了解MySQL数据库',
            'responsibilities': '1. 负责后端API开发\n2. 数据库设计和优化\n3. 系统架构设计',
            'salary_min': Decimal('12000.00'),
            'salary_max': Decimal('20000.00'),
            'location': '北京',
            'employment_type': '全职',
            'experience_required': '3-5年',
            'education_required': '本科及以上',
            'positions_count': 2,
            'priority': 'high',
            'status': 'published',
            'deadline': date.today() + timedelta(days=30)
        },
        {
            'title': 'HR专员',
            'department': hr_dept,
            'description': '负责人力资源日常管理工作',
            'requirements': '2年以上HR工作经验，熟悉劳动法规',
            'responsibilities': '1. 员工招聘和入职\n2. 考勤管理\n3. 薪资核算',
            'salary_min': Decimal('8000.00'),
            'salary_max': Decimal('12000.00'),
            'location': '北京',
            'employment_type': '全职',
            'experience_required': '2-3年',
            'education_required': '本科及以上',
            'positions_count': 1,
            'priority': 'medium',
            'status': 'published',
            'deadline': date.today() + timedelta(days=20)
        }
    ]
    
    for pos_data in positions:
        JobPosition.objects.create(**pos_data)
    
    print("✓ 创建招聘职位")

def create_candidates():
    """创建候选人"""
    candidates = [
        {
            'name': '陈小明',
            'email': 'chenxiaoming@email.com',
            'phone': '13900139001',
            'gender': 'M',
            'age': 28,
            'education': '本科',
            'experience_years': 4,
            'current_company': '某科技公司',
            'current_position': 'Python开发工程师',
            'expected_salary': Decimal('15000.00'),
            'skills': 'Python, Django, MySQL, Redis, Docker',
            'self_introduction': '4年Python开发经验，熟悉Web开发，有大型项目经验。'
        },
        {
            'name': '刘小红',
            'email': 'liuxiaohong@email.com',
            'phone': '13900139002',
            'gender': 'F',
            'age': 26,
            'education': '本科',
            'experience_years': 3,
            'current_company': '某咨询公司',
            'current_position': 'HR专员',
            'expected_salary': Decimal('10000.00'),
            'skills': '招聘, 薪酬管理, 员工关系',
            'self_introduction': '3年HR工作经验，熟悉招聘流程和薪酬管理。'
        }
    ]
    
    for cand_data in candidates:
        Candidate.objects.create(**cand_data)
    
    print("✓ 创建候选人数据")

def main():
    """主函数"""
    print("开始初始化HR管理系统数据...")
    
    try:
        create_superuser()
        create_departments()
        create_users_and_employees()
        create_leave_types()
        create_salary_structures()
        create_attendance_settings()
        create_tax_settings()
        create_job_positions()
        create_candidates()
        
        print("\n🎉 数据初始化完成！")
        print("\n登录信息：")
        print("管理员账号: admin / admin123")
        print("员工账号: zhangsan / 123456 (或其他员工账号)")
        print("\n请运行以下命令启动服务器：")
        print("python manage.py runserver")
        
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
