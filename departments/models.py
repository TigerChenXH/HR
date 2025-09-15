from django.db import models
from django.contrib.auth.models import User


class Department(models.Model):
    """部门模型"""
    name = models.CharField('部门名称', max_length=100)
    code = models.CharField('部门编码', max_length=20, unique=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, 
                              verbose_name='上级部门', related_name='children')
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                               verbose_name='部门负责人', related_name='managed_departments')
    description = models.TextField('部门描述', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    is_active = models.BooleanField('是否启用', default=True)

    class Meta:
        verbose_name = '部门'
        verbose_name_plural = '部门'
        ordering = ['code']

    def __str__(self):
        return self.name

    def get_full_name(self):
        """获取完整部门路径"""
        if self.parent:
            return f"{self.parent.get_full_name()} > {self.name}"
        return self.name

    def get_employee_count(self):
        """获取部门员工数量（包括子部门）"""
        from employees.models import Employee
        count = Employee.objects.filter(department=self, is_active=True).count()
        for child in self.children.all():
            count += child.get_employee_count()
        return count

    def get_all_children(self):
        """获取所有子部门（递归）"""
        children = list(self.children.all())
        for child in self.children.all():
            children.extend(child.get_all_children())
        return children
