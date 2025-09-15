from django import forms
from django.contrib.auth.models import User
from .models import JobPosition, Candidate, JobApplication, Interview, OfferLetter
from departments.models import Department
from datetime import date, datetime, timedelta


class JobPositionForm(forms.ModelForm):
    """职位表单"""
    
    class Meta:
        model = JobPosition
        fields = [
            'title', 'department', 'description', 'requirements', 'responsibilities',
            'salary_min', 'salary_max', 'location', 'employment_type', 'experience_required',
            'education_required', 'positions_count', 'priority', 'status', 'deadline'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入职位名称'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': '请输入职位描述'}),
            'requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '请输入任职要求'}),
            'responsibilities': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '请输入工作职责'}),
            'salary_min': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '最低薪资'}),
            'salary_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '最高薪资'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '工作地点'}),
            'employment_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '雇佣类型'}),
            'experience_required': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '经验要求'}),
            'education_required': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '学历要求'}),
            'positions_count': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].queryset = Department.objects.filter(is_active=True)

    def clean(self):
        cleaned_data = super().clean()
        salary_min = cleaned_data.get('salary_min')
        salary_max = cleaned_data.get('salary_max')
        deadline = cleaned_data.get('deadline')
        
        if salary_min and salary_max and salary_min > salary_max:
            raise forms.ValidationError('最低薪资不能高于最高薪资')
        
        if deadline and deadline < date.today():
            raise forms.ValidationError('截止日期不能早于今天')
        
        return cleaned_data


class CandidateForm(forms.ModelForm):
    """候选人表单"""
    
    class Meta:
        model = Candidate
        fields = [
            'name', 'email', 'phone', 'gender', 'age', 'education', 'experience_years',
            'current_company', 'current_position', 'expected_salary', 'resume',
            'skills', 'self_introduction'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入姓名'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': '请输入邮箱'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '请输入手机号码'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'min': 18, 'max': 65}),
            'education': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '学历'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'current_company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '当前公司'}),
            'current_position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '当前职位'}),
            'expected_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '期望薪资'}),
            'resume': forms.FileInput(attrs={'class': 'form-control'}),
            'skills': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '技能描述'}),
            'self_introduction': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '自我介绍'}),
        }


class JobApplicationForm(forms.ModelForm):
    """求职申请表单"""
    
    class Meta:
        model = JobApplication
        fields = ['position', 'candidate', 'cover_letter']
        widgets = {
            'position': forms.Select(attrs={'class': 'form-select'}),
            'candidate': forms.Select(attrs={'class': 'form-select'}),
            'cover_letter': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': '请输入求职信'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['position'].queryset = JobPosition.objects.filter(status='published')
        self.fields['candidate'].queryset = Candidate.objects.all()

    def clean(self):
        cleaned_data = super().clean()
        position = cleaned_data.get('position')
        candidate = cleaned_data.get('candidate')
        
        if position and candidate:
            # 检查是否已经申请过该职位
            existing = JobApplication.objects.filter(position=position, candidate=candidate)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            
            if existing.exists():
                raise forms.ValidationError(f'{candidate.name} 已经申请过 {position.title} 职位')
        
        return cleaned_data


class InterviewForm(forms.ModelForm):
    """面试表单"""
    
    class Meta:
        model = Interview
        fields = [
            'interview_type', 'scheduled_time', 'duration', 'location',
            'technical_score', 'communication_score', 'experience_score',
            'overall_score', 'feedback', 'recommendation'
        ]
        widgets = {
            'interview_type': forms.Select(attrs={'class': 'form-select'}),
            'scheduled_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'duration': forms.NumberInput(attrs={'class': 'form-control', 'min': 15, 'max': 300}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '面试地点'}),
            'technical_score': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'communication_score': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'experience_score': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'overall_score': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'feedback': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '面试反馈'}),
            'recommendation': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_scheduled_time(self):
        scheduled_time = self.cleaned_data.get('scheduled_time')
        if scheduled_time and scheduled_time < datetime.now():
            raise forms.ValidationError('面试时间不能早于当前时间')
        return scheduled_time


class OfferLetterForm(forms.ModelForm):
    """Offer信表单"""
    
    class Meta:
        model = OfferLetter
        fields = [
            'salary', 'start_date', 'probation_period', 'benefits',
            'other_terms', 'valid_until'
        ]
        widgets = {
            'salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '薪资'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'probation_period': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 12}),
            'benefits': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '福利待遇'}),
            'other_terms': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '其他条款'}),
            'valid_until': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 设置默认值
        if not self.instance.pk:
            self.fields['start_date'].initial = date.today() + timedelta(days=30)
            self.fields['valid_until'].initial = date.today() + timedelta(days=7)

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        valid_until = cleaned_data.get('valid_until')
        
        if start_date and start_date < date.today():
            raise forms.ValidationError('入职日期不能早于今天')
        
        if valid_until and valid_until < date.today():
            raise forms.ValidationError('有效期不能早于今天')
        
        return cleaned_data


class ApplicationReviewForm(forms.ModelForm):
    """申请审核表单"""
    
    class Meta:
        model = JobApplication
        fields = ['status', 'rating', 'notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '审核备注'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 只显示审核相关的状态选项
        self.fields['status'].choices = [
            ('reviewing', '审核中'),
            ('interview_scheduled', '安排面试'),
            ('rejected', '拒绝'),
        ]
