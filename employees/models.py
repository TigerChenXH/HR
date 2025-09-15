from django.db import models
from django.contrib.auth.models import User
from departments.models import Department


class Employee(models.Model):
    """员工模型"""
    GENDER_CHOICES = [
        ('M', '男'),
        ('F', '女'),
    ]
    
    STATUS_CHOICES = [
        ('probation', '试用期'),
        ('regular', '正式员工'),
        ('intern', '实习生'),
        ('contract', '合同工'),
    ]
    
    # 基本信息
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='用户账号')
    employee_id = models.CharField('员工编号', max_length=20, unique=True)
    name = models.CharField('姓名', max_length=50)
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES)
    birth_date = models.DateField('出生日期', null=True, blank=True)
    phone = models.CharField('手机号码', max_length=20)
    email = models.EmailField('邮箱')
    id_card = models.CharField('身份证号', max_length=18, unique=True)
    address = models.TextField('家庭住址', blank=True)
    
    # 工作信息
    department = models.ForeignKey(Department, on_delete=models.PROTECT, verbose_name='部门')
    position = models.CharField('职位', max_length=100)
    hire_date = models.DateField('入职日期')
    status = models.CharField('员工状态', max_length=20, choices=STATUS_CHOICES, default='probation')
    salary = models.DecimalField('基本工资', max_digits=10, decimal_places=2, default=0)
    
    # 其他信息
    avatar = models.ImageField('头像', upload_to='avatars/', null=True, blank=True)
    emergency_contact = models.CharField('紧急联系人', max_length=50, blank=True)
    emergency_phone = models.CharField('紧急联系电话', max_length=20, blank=True)
    
    # 系统字段
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    is_active = models.BooleanField('是否在职', default=True)

    class Meta:
        verbose_name = '员工'
        verbose_name_plural = '员工'
        ordering = ['employee_id']

    def __str__(self):
        return f"{self.employee_id} - {self.name}"

    def get_full_info(self):
        """获取员工完整信息"""
        return f"{self.name} ({self.employee_id}) - {self.department.name} - {self.position}"

    def get_work_years(self):
        """计算工龄"""
        from datetime import date
        today = date.today()
        return today.year - self.hire_date.year - ((today.month, today.day) < (self.hire_date.month, self.hire_date.day))

    def get_age(self):
        """计算年龄"""
        if not self.birth_date:
            return None
        from datetime import date
        today = date.today()
        return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
