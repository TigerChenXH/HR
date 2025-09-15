from django.db import models
from django.contrib.auth.models import User
from departments.models import Department
from employees.models import Employee


class JobPosition(models.Model):
    """职位模型"""
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('published', '已发布'),
        ('closed', '已关闭'),
        ('filled', '已招满'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', '低'),
        ('medium', '中'),
        ('high', '高'),
        ('urgent', '紧急'),
    ]
    
    title = models.CharField('职位名称', max_length=200)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name='所属部门')
    description = models.TextField('职位描述')
    requirements = models.TextField('任职要求')
    responsibilities = models.TextField('工作职责')
    salary_min = models.DecimalField('最低薪资', max_digits=10, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField('最高薪资', max_digits=10, decimal_places=2, null=True, blank=True)
    location = models.CharField('工作地点', max_length=200)
    employment_type = models.CharField('雇佣类型', max_length=50, default='全职')
    experience_required = models.CharField('经验要求', max_length=100, blank=True)
    education_required = models.CharField('学历要求', max_length=100, blank=True)
    positions_count = models.IntegerField('招聘人数', default=1)
    priority = models.CharField('优先级', max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    recruiter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 verbose_name='招聘负责人', related_name='recruiting_positions')
    deadline = models.DateField('截止日期', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '职位'
        verbose_name_plural = '职位'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.department.name}"

    def get_application_count(self):
        """获取申请人数"""
        return self.applications.count()

    def get_interview_count(self):
        """获取面试人数"""
        return self.applications.filter(status__in=['interview_scheduled', 'interviewed']).count()


class Candidate(models.Model):
    """候选人模型"""
    name = models.CharField('姓名', max_length=100)
    email = models.EmailField('邮箱')
    phone = models.CharField('手机号码', max_length=20)
    gender = models.CharField('性别', max_length=10, choices=[('M', '男'), ('F', '女')], blank=True)
    age = models.IntegerField('年龄', null=True, blank=True)
    education = models.CharField('学历', max_length=100, blank=True)
    experience_years = models.IntegerField('工作年限', null=True, blank=True)
    current_company = models.CharField('当前公司', max_length=200, blank=True)
    current_position = models.CharField('当前职位', max_length=200, blank=True)
    expected_salary = models.DecimalField('期望薪资', max_digits=10, decimal_places=2, null=True, blank=True)
    resume = models.FileField('简历文件', upload_to='resumes/', null=True, blank=True)
    skills = models.TextField('技能', blank=True)
    self_introduction = models.TextField('自我介绍', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '候选人'
        verbose_name_plural = '候选人'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.email}"


class JobApplication(models.Model):
    """求职申请模型"""
    STATUS_CHOICES = [
        ('submitted', '已提交'),
        ('reviewing', '审核中'),
        ('interview_scheduled', '面试安排'),
        ('interviewed', '已面试'),
        ('offer_sent', '已发Offer'),
        ('hired', '已录用'),
        ('rejected', '已拒绝'),
        ('withdrawn', '已撤回'),
    ]
    
    position = models.ForeignKey(JobPosition, on_delete=models.CASCADE, verbose_name='申请职位', related_name='applications')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, verbose_name='候选人', related_name='applications')
    cover_letter = models.TextField('求职信', blank=True)
    status = models.CharField('状态', max_length=30, choices=STATUS_CHOICES, default='submitted')
    rating = models.IntegerField('评分', null=True, blank=True, help_text='1-10分')
    notes = models.TextField('备注', blank=True)
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                verbose_name='审核人', related_name='reviewed_applications')
    review_time = models.DateTimeField('审核时间', null=True, blank=True)
    created_at = models.DateTimeField('申请时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '求职申请'
        verbose_name_plural = '求职申请'
        ordering = ['-created_at']
        unique_together = ['position', 'candidate']

    def __str__(self):
        return f"{self.candidate.name} 申请 {self.position.title}"


class Interview(models.Model):
    """面试记录模型"""
    TYPE_CHOICES = [
        ('phone', '电话面试'),
        ('video', '视频面试'),
        ('onsite', '现场面试'),
        ('group', '群面'),
    ]
    
    STATUS_CHOICES = [
        ('scheduled', '已安排'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
        ('rescheduled', '已改期'),
    ]
    
    application = models.ForeignKey(JobApplication, on_delete=models.CASCADE, verbose_name='求职申请', related_name='interviews')
    interview_type = models.CharField('面试类型', max_length=20, choices=TYPE_CHOICES, default='onsite')
    scheduled_time = models.DateTimeField('面试时间')
    duration = models.IntegerField('面试时长(分钟)', default=60)
    location = models.CharField('面试地点', max_length=200, blank=True)
    interviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   verbose_name='面试官', related_name='conducted_interviews')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='scheduled')
    
    # 面试评价
    technical_score = models.IntegerField('技术能力', null=True, blank=True, help_text='1-10分')
    communication_score = models.IntegerField('沟通能力', null=True, blank=True, help_text='1-10分')
    experience_score = models.IntegerField('工作经验', null=True, blank=True, help_text='1-10分')
    overall_score = models.IntegerField('综合评分', null=True, blank=True, help_text='1-10分')
    feedback = models.TextField('面试反馈', blank=True)
    recommendation = models.CharField('推荐结果', max_length=20, 
                                    choices=[('hire', '推荐录用'), ('reject', '不推荐'), ('pending', '待定')],
                                    blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '面试记录'
        verbose_name_plural = '面试记录'
        ordering = ['-scheduled_time']

    def __str__(self):
        return f"{self.application.candidate.name} - {self.application.position.title} - {self.get_interview_type_display()}"

    def get_average_score(self):
        """计算平均分"""
        scores = [self.technical_score, self.communication_score, self.experience_score]
        valid_scores = [s for s in scores if s is not None]
        if valid_scores:
            return sum(valid_scores) / len(valid_scores)
        return None


class OfferLetter(models.Model):
    """Offer信模型"""
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('sent', '已发送'),
        ('accepted', '已接受'),
        ('rejected', '已拒绝'),
        ('expired', '已过期'),
    ]
    
    application = models.OneToOneField(JobApplication, on_delete=models.CASCADE, verbose_name='求职申请', related_name='offer')
    salary = models.DecimalField('薪资', max_digits=10, decimal_places=2)
    start_date = models.DateField('入职日期')
    probation_period = models.IntegerField('试用期(月)', default=3)
    benefits = models.TextField('福利待遇', blank=True)
    other_terms = models.TextField('其他条款', blank=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    valid_until = models.DateField('有效期至')
    sent_date = models.DateTimeField('发送时间', null=True, blank=True)
    response_date = models.DateTimeField('回复时间', null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                  verbose_name='创建人', related_name='created_offers')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = 'Offer信'
        verbose_name_plural = 'Offer信'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.application.candidate.name} - {self.application.position.title} - Offer"
