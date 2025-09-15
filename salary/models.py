from django.db import models
from employees.models import Employee
from decimal import Decimal
from datetime import date


class SalaryStructure(models.Model):
    """薪资结构模型"""
    name = models.CharField('薪资结构名称', max_length=100)
    basic_salary = models.DecimalField('基本工资', max_digits=10, decimal_places=2)
    housing_allowance = models.DecimalField('住房补贴', max_digits=10, decimal_places=2, default=0)
    transport_allowance = models.DecimalField('交通补贴', max_digits=10, decimal_places=2, default=0)
    meal_allowance = models.DecimalField('餐费补贴', max_digits=10, decimal_places=2, default=0)
    communication_allowance = models.DecimalField('通讯补贴', max_digits=10, decimal_places=2, default=0)
    performance_bonus_rate = models.DecimalField('绩效奖金比例', max_digits=5, decimal_places=2, default=0, help_text='百分比，如20表示20%')
    overtime_rate = models.DecimalField('加班费率', max_digits=5, decimal_places=2, default=1.5, help_text='倍数，如1.5表示1.5倍')
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '薪资结构'
        verbose_name_plural = '薪资结构'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_total_allowances(self):
        """获取总补贴"""
        return self.housing_allowance + self.transport_allowance + self.meal_allowance + self.communication_allowance


class SalaryRecord(models.Model):
    """薪资记录模型"""
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('calculated', '已计算'),
        ('approved', '已审批'),
        ('paid', '已发放'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='员工')
    year = models.IntegerField('年份')
    month = models.IntegerField('月份')
    salary_structure = models.ForeignKey(SalaryStructure, on_delete=models.PROTECT, verbose_name='薪资结构')
    
    # 基本薪资
    basic_salary = models.DecimalField('基本工资', max_digits=10, decimal_places=2)
    housing_allowance = models.DecimalField('住房补贴', max_digits=10, decimal_places=2, default=0)
    transport_allowance = models.DecimalField('交通补贴', max_digits=10, decimal_places=2, default=0)
    meal_allowance = models.DecimalField('餐费补贴', max_digits=10, decimal_places=2, default=0)
    communication_allowance = models.DecimalField('通讯补贴', max_digits=10, decimal_places=2, default=0)
    
    # 奖金和加班费
    performance_bonus = models.DecimalField('绩效奖金', max_digits=10, decimal_places=2, default=0)
    overtime_pay = models.DecimalField('加班费', max_digits=10, decimal_places=2, default=0)
    other_bonus = models.DecimalField('其他奖金', max_digits=10, decimal_places=2, default=0)
    
    # 扣除项
    social_insurance = models.DecimalField('社保扣除', max_digits=10, decimal_places=2, default=0)
    housing_fund = models.DecimalField('公积金扣除', max_digits=10, decimal_places=2, default=0)
    income_tax = models.DecimalField('个人所得税', max_digits=10, decimal_places=2, default=0)
    other_deduction = models.DecimalField('其他扣除', max_digits=10, decimal_places=2, default=0)
    
    # 统计字段
    gross_salary = models.DecimalField('应发工资', max_digits=10, decimal_places=2, default=0)
    net_salary = models.DecimalField('实发工资', max_digits=10, decimal_places=2, default=0)
    
    # 工作统计
    work_days = models.IntegerField('工作天数', default=22)
    actual_work_days = models.IntegerField('实际工作天数', default=22)
    overtime_hours = models.DecimalField('加班小时数', max_digits=5, decimal_places=1, default=0)
    
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    remark = models.TextField('备注', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '薪资记录'
        verbose_name_plural = '薪资记录'
        ordering = ['-year', '-month', 'employee__employee_id']
        unique_together = ['employee', 'year', 'month']

    def __str__(self):
        return f"{self.employee.name} - {self.year}年{self.month}月"

    def calculate_salary(self):
        """计算薪资"""
        # 计算应发工资
        self.gross_salary = (
            self.basic_salary + self.housing_allowance + self.transport_allowance +
            self.meal_allowance + self.communication_allowance + self.performance_bonus +
            self.overtime_pay + self.other_bonus
        )
        
        # 计算个人所得税
        self.income_tax = self.calculate_income_tax()
        
        # 计算实发工资
        self.net_salary = (
            self.gross_salary - self.social_insurance - self.housing_fund -
            self.income_tax - self.other_deduction
        )
        
        self.status = 'calculated'

    def calculate_income_tax(self):
        """计算个人所得税（简化版）"""
        # 个税起征点
        tax_threshold = Decimal('5000')
        
        # 应纳税所得额 = 应发工资 - 社保 - 公积金 - 起征点
        taxable_income = self.gross_salary - self.social_insurance - self.housing_fund - tax_threshold
        
        if taxable_income <= 0:
            return Decimal('0')
        
        # 简化的个税计算（累进税率）
        tax = Decimal('0')
        
        # 3%税率：不超过3000元的部分
        if taxable_income <= 3000:
            tax = taxable_income * Decimal('0.03')
        # 10%税率：超过3000元至12000元的部分
        elif taxable_income <= 12000:
            tax = 3000 * Decimal('0.03') + (taxable_income - 3000) * Decimal('0.10')
        # 20%税率：超过12000元至25000元的部分
        elif taxable_income <= 25000:
            tax = 3000 * Decimal('0.03') + 9000 * Decimal('0.10') + (taxable_income - 12000) * Decimal('0.20')
        # 更高税率可以继续添加
        else:
            tax = 3000 * Decimal('0.03') + 9000 * Decimal('0.10') + 13000 * Decimal('0.20') + (taxable_income - 25000) * Decimal('0.25')
        
        return tax.quantize(Decimal('0.01'))


class SalaryPayment(models.Model):
    """薪资发放记录模型"""
    PAYMENT_METHOD_CHOICES = [
        ('bank_transfer', '银行转账'),
        ('cash', '现金'),
        ('check', '支票'),
    ]
    
    salary_record = models.OneToOneField(SalaryRecord, on_delete=models.CASCADE, verbose_name='薪资记录')
    payment_date = models.DateField('发放日期')
    payment_method = models.CharField('发放方式', max_length=20, choices=PAYMENT_METHOD_CHOICES, default='bank_transfer')
    bank_account = models.CharField('银行账号', max_length=50, blank=True)
    payment_reference = models.CharField('支付凭证号', max_length=100, blank=True)
    remark = models.TextField('备注', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '薪资发放记录'
        verbose_name_plural = '薪资发放记录'
        ordering = ['-payment_date']

    def __str__(self):
        return f"{self.salary_record.employee.name} - {self.salary_record.year}年{self.salary_record.month}月 - 已发放"


class TaxSettings(models.Model):
    """个税设置模型"""
    threshold = models.DecimalField('起征点', max_digits=10, decimal_places=2, default=5000)
    social_insurance_rate = models.DecimalField('社保费率', max_digits=5, decimal_places=2, default=10.5, help_text='百分比')
    housing_fund_rate = models.DecimalField('公积金费率', max_digits=5, decimal_places=2, default=12, help_text='百分比')
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '个税设置'
        verbose_name_plural = '个税设置'

    def __str__(self):
        return f"个税设置 - 起征点{self.threshold}元"
