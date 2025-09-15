from django import forms
from .models import LeaveApplication, OvertimeRecord, AttendanceRecord, LeaveType
from datetime import datetime, timedelta


class AttendanceRecordForm(forms.ModelForm):
    """考勤记录表单"""
    
    class Meta:
        model = AttendanceRecord
        fields = ['record_type', 'location', 'remark']
        widgets = {
            'record_type': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入打卡地点'}),
            'remark': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '备注信息'}),
        }


class LeaveApplicationForm(forms.ModelForm):
    """请假申请表单"""
    
    class Meta:
        model = LeaveApplication
        fields = ['leave_type', 'start_date', 'end_date', 'reason']
        widgets = {
            'leave_type': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '请输入请假原因'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['leave_type'].queryset = LeaveType.objects.filter(is_active=True)

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if start_date and end_date:
            if start_date > end_date:
                raise forms.ValidationError('开始日期不能晚于结束日期')
            
            if start_date < datetime.now().date():
                raise forms.ValidationError('开始日期不能早于今天')
            
            # 计算请假天数
            days = (end_date - start_date).days + 1
            cleaned_data['days'] = days
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if hasattr(self, 'cleaned_data') and 'days' in self.cleaned_data:
            instance.days = self.cleaned_data['days']
        if commit:
            instance.save()
        return instance


class OvertimeRecordForm(forms.ModelForm):
    """加班记录表单"""
    
    class Meta:
        model = OvertimeRecord
        fields = ['date', 'start_time', 'end_time', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '请输入加班原因'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get('date')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        
        if date and date > datetime.now().date():
            raise forms.ValidationError('加班日期不能是未来日期')
        
        if start_time and end_time:
            if start_time >= end_time:
                raise forms.ValidationError('开始时间必须早于结束时间')
            
            # 计算加班小时数
            start_datetime = datetime.combine(datetime.now().date(), start_time)
            end_datetime = datetime.combine(datetime.now().date(), end_time)
            hours = (end_datetime - start_datetime).total_seconds() / 3600
            cleaned_data['hours'] = round(hours, 1)
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if hasattr(self, 'cleaned_data') and 'hours' in self.cleaned_data:
            instance.hours = self.cleaned_data['hours']
        if commit:
            instance.save()
        return instance


class LeaveApprovalForm(forms.ModelForm):
    """请假审批表单"""
    
    class Meta:
        model = LeaveApplication
        fields = ['status', 'approval_comment']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'approval_comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '请输入审批意见'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 只显示审批相关的状态选项
        self.fields['status'].choices = [
            ('approved', '批准'),
            ('rejected', '拒绝'),
        ]


class OvertimeApprovalForm(forms.ModelForm):
    """加班审批表单"""
    
    class Meta:
        model = OvertimeRecord
        fields = ['status', 'approval_comment']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'approval_comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '请输入审批意见'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 只显示审批相关的状态选项
        self.fields['status'].choices = [
            ('approved', '批准'),
            ('rejected', '拒绝'),
        ]
