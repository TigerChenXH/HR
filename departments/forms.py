from django import forms
from django.contrib.auth.models import User
from .models import Department


class DepartmentForm(forms.ModelForm):
    """部门表单"""
    
    class Meta:
        model = Department
        fields = ['name', 'code', 'parent', 'manager', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入部门名称'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入部门编码'}),
            'parent': forms.Select(attrs={'class': 'form-select'}),
            'manager': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '请输入部门描述'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 只显示活跃的部门作为上级部门选项
        self.fields['parent'].queryset = Department.objects.filter(is_active=True)
        self.fields['parent'].empty_label = "无上级部门"
        
        # 只显示活跃的用户作为负责人选项
        self.fields['manager'].queryset = User.objects.filter(is_active=True)
        self.fields['manager'].empty_label = "请选择负责人"
        
        # 如果是编辑模式，排除自己作为上级部门
        if self.instance.pk:
            self.fields['parent'].queryset = self.fields['parent'].queryset.exclude(pk=self.instance.pk)

    def clean_parent(self):
        """验证上级部门不能形成循环引用"""
        parent = self.cleaned_data.get('parent')
        if parent and self.instance.pk:
            # 检查是否会形成循环引用
            current = parent
            while current:
                if current.pk == self.instance.pk:
                    raise forms.ValidationError("不能选择自己或下级部门作为上级部门")
                current = current.parent
        return parent
