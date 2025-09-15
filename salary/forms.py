from django import forms
from .models import SalaryRecord, SalaryStructure, SalaryPayment, TaxSettings
from employees.models import Employee
from datetime import date


class SalaryRecordForm(forms.ModelForm):
    """薪资记录表单"""
    
    class Meta:
        model = SalaryRecord
        fields = [
            'employee', 'year', 'month', 'salary_structure',
            'basic_salary', 'housing_allowance', 'transport_allowance',
            'meal_allowance', 'communication_allowance', 'performance_bonus',
            'other_bonus', 'social_insurance', 'housing_fund', 'other_deduction',
            'work_days', 'actual_work_days', 'remark'
        ]
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-select'}),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
            'month': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 12}),
            'salary_structure': forms.Select(attrs={'class': 'form-select'}),
            'basic_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'housing_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'transport_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'meal_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'communication_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'performance_bonus': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'other_bonus': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'social_insurance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'housing_fund': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'other_deduction': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'work_days': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 31}),
            'actual_work_days': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 31}),
            'remark': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].queryset = Employee.objects.filter(is_active=True)
        self.fields['salary_structure'].queryset = SalaryStructure.objects.filter(is_active=True)
        
        # 设置默认值
        if not self.instance.pk:
            current_date = date.today()
            self.fields['year'].initial = current_date.year
            self.fields['month'].initial = current_date.month

    def clean(self):
        cleaned_data = super().clean()
        employee = cleaned_data.get('employee')
        year = cleaned_data.get('year')
        month = cleaned_data.get('month')
        
        if employee and year and month:
            # 检查是否已存在相同的薪资记录
            existing = SalaryRecord.objects.filter(
                employee=employee,
                year=year,
                month=month
            )
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            
            if existing.exists():
                raise forms.ValidationError(f'{employee.name} 在 {year}年{month}月 的薪资记录已存在')
        
        return cleaned_data


class SalaryStructureForm(forms.ModelForm):
    """薪资结构表单"""
    
    class Meta:
        model = SalaryStructure
        fields = [
            'name', 'basic_salary', 'housing_allowance', 'transport_allowance',
            'meal_allowance', 'communication_allowance', 'performance_bonus_rate',
            'overtime_rate'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入薪资结构名称'}),
            'basic_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '基本工资'}),
            'housing_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '住房补贴'}),
            'transport_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '交通补贴'}),
            'meal_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '餐费补贴'}),
            'communication_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '通讯补贴'}),
            'performance_bonus_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '绩效奖金比例(%)'}),
            'overtime_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '加班费率(倍数)'}),
        }


class SalaryPaymentForm(forms.ModelForm):
    """薪资发放表单"""
    
    class Meta:
        model = SalaryPayment
        fields = ['payment_date', 'payment_method', 'bank_account', 'payment_reference', 'remark']
        widgets = {
            'payment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'bank_account': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '银行账号'}),
            'payment_reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '支付凭证号'}),
            'remark': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '备注信息'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 设置默认发放日期为今天
        if not self.instance.pk:
            self.fields['payment_date'].initial = date.today()


class TaxSettingsForm(forms.ModelForm):
    """个税设置表单"""
    
    class Meta:
        model = TaxSettings
        fields = ['threshold', 'social_insurance_rate', 'housing_fund_rate']
        widgets = {
            'threshold': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '个税起征点'}),
            'social_insurance_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '社保费率(%)'}),
            'housing_fund_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '公积金费率(%)'}),
        }


class SalaryBatchCreateForm(forms.Form):
    """批量创建薪资记录表单"""
    year = forms.IntegerField(
        label='年份',
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    month = forms.IntegerField(
        label='月份',
        min_value=1,
        max_value=12,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    department = forms.ModelChoiceField(
        label='部门',
        queryset=None,
        required=False,
        empty_label='所有部门',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from departments.models import Department
        self.fields['department'].queryset = Department.objects.filter(is_active=True)
        
        # 设置默认值
        current_date = date.today()
        self.fields['year'].initial = current_date.year
        self.fields['month'].initial = current_date.month
