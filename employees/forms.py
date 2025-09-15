from django import forms
from django.contrib.auth.models import User
from .models import Employee
from departments.models import Department


class EmployeeForm(forms.ModelForm):
    """员工表单"""
    username = forms.CharField(label='用户名', max_length=150, help_text='用于登录系统')
    password = forms.CharField(label='密码', widget=forms.PasswordInput(), required=False, 
                              help_text='留空则不修改密码')
    
    class Meta:
        model = Employee
        fields = [
            'employee_id', 'name', 'gender', 'birth_date', 'phone', 'email', 'id_card',
            'address', 'department', 'position', 'hire_date', 'status', 'salary',
            'avatar', 'emergency_contact', 'emergency_phone'
        ]
        widgets = {
            'employee_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入员工编号'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入姓名'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入手机号码'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': '请输入邮箱'}),
            'id_card': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入身份证号'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '请输入家庭住址'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入职位'}),
            'hire_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'salary': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '请输入基本工资', 'step': '0.01'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入紧急联系人'}),
            'emergency_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入紧急联系电话'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].queryset = Department.objects.filter(is_active=True)
        
        if self.instance.pk:
            # 编辑模式
            self.fields['username'].initial = self.instance.user.username
            self.fields['password'].help_text = '留空则不修改密码'
        else:
            # 创建模式
            self.fields['password'].required = True

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if self.instance.pk:
            # 编辑模式，排除当前用户
            if User.objects.filter(username=username).exclude(pk=self.instance.user.pk).exists():
                raise forms.ValidationError('该用户名已存在')
        else:
            # 创建模式
            if User.objects.filter(username=username).exists():
                raise forms.ValidationError('该用户名已存在')
        return username

    def clean_employee_id(self):
        employee_id = self.cleaned_data.get('employee_id')
        if self.instance.pk:
            # 编辑模式，排除当前员工
            if Employee.objects.filter(employee_id=employee_id).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError('该员工编号已存在')
        else:
            # 创建模式
            if Employee.objects.filter(employee_id=employee_id).exists():
                raise forms.ValidationError('该员工编号已存在')
        return employee_id

    def clean_id_card(self):
        id_card = self.cleaned_data.get('id_card')
        if self.instance.pk:
            # 编辑模式，排除当前员工
            if Employee.objects.filter(id_card=id_card).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError('该身份证号已存在')
        else:
            # 创建模式
            if Employee.objects.filter(id_card=id_card).exists():
                raise forms.ValidationError('该身份证号已存在')
        return id_card

    def save(self, commit=True):
        employee = super().save(commit=False)
        
        if self.instance.pk:
            # 编辑模式
            user = employee.user
            user.username = self.cleaned_data['username']
            user.email = employee.email
            user.first_name = employee.name
            if self.cleaned_data['password']:
                user.set_password(self.cleaned_data['password'])
            if commit:
                user.save()
        else:
            # 创建模式
            user = User.objects.create_user(
                username=self.cleaned_data['username'],
                password=self.cleaned_data['password'],
                email=employee.email,
                first_name=employee.name
            )
            employee.user = user
        
        if commit:
            employee.save()
        return employee


class EmployeeImportForm(forms.Form):
    """员工导入表单"""
    file = forms.FileField(
        label='Excel文件',
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.xlsx,.xls'}),
        help_text='请上传Excel文件，格式：员工编号、姓名、性别、出生日期、手机号码、邮箱、身份证号、部门、职位、入职日期、员工状态、基本工资'
    )
