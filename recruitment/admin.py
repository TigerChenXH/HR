from django.contrib import admin
from .models import JobPosition, Candidate, JobApplication, Interview, OfferLetter


@admin.register(JobPosition)
class JobPositionAdmin(admin.ModelAdmin):
    """职位管理后台"""
    list_display = ['title', 'department', 'status', 'priority', 'positions_count', 'get_application_count', 'deadline', 'created_at']
    list_filter = ['status', 'priority', 'department', 'created_at']
    search_fields = ['title', 'description', 'requirements']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    
    def get_application_count(self, obj):
        return obj.get_application_count()
    get_application_count.short_description = '申请人数'


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    """候选人管理后台"""
    list_display = ['name', 'email', 'phone', 'current_company', 'current_position', 'expected_salary', 'created_at']
    list_filter = ['gender', 'education', 'created_at']
    search_fields = ['name', 'email', 'phone', 'current_company', 'current_position']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    """求职申请管理后台"""
    list_display = ['candidate', 'position', 'status', 'rating', 'reviewer', 'get_status_display', 'created_at']
    list_filter = ['status', 'position__department', 'created_at']
    search_fields = ['candidate__name', 'position__title', 'cover_letter']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)
    
    actions = ['approve_applications', 'reject_applications', 'schedule_interview']
    
    def get_status_display(self, obj):
        """获取状态显示"""
        status_dict = {
            'submitted': '已提交',
            'reviewing': '审核中',
            'interview': '面试中',
            'offer': '发放Offer',
            'hired': '已录用',
            'rejected': '已拒绝'
        }
        return status_dict.get(obj.status, obj.status)
    get_status_display.short_description = '状态'
    
    def approve_applications(self, request, queryset):
        """批量通过申请"""
        updated = queryset.filter(status='submitted').update(status='reviewing')
        self.message_user(request, f'成功通过 {updated} 个申请')
    approve_applications.short_description = '通过选中的申请'
    
    def reject_applications(self, request, queryset):
        """批量拒绝申请"""
        updated = queryset.update(status='rejected')
        self.message_user(request, f'成功拒绝 {updated} 个申请')
    reject_applications.short_description = '拒绝选中的申请'
    
    def schedule_interview(self, request, queryset):
        """安排面试"""
        updated = queryset.filter(status='reviewing').update(status='interview')
        self.message_user(request, f'成功安排 {updated} 个面试')
    schedule_interview.short_description = '安排面试'


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    """面试记录管理后台"""
    list_display = ['get_candidate_name', 'get_position_title', 'interview_type', 'scheduled_time', 'status', 'interviewer', 'overall_score', 'recommendation']
    list_filter = ['status', 'interview_type', 'recommendation', 'scheduled_time']
    search_fields = ['application__candidate__name', 'application__position__title']
    ordering = ['-scheduled_time']
    date_hierarchy = 'scheduled_time'
    readonly_fields = ('created_at',)
    
    actions = ['complete_interviews', 'cancel_interviews']
    
    def get_candidate_name(self, obj):
        return obj.application.candidate.name
    get_candidate_name.short_description = '候选人'
    get_candidate_name.admin_order_field = 'application__candidate__name'
    
    def get_position_title(self, obj):
        return obj.application.position.title
    get_position_title.short_description = '职位'
    get_position_title.admin_order_field = 'application__position__title'
    
    def complete_interviews(self, request, queryset):
        updated = queryset.filter(status='scheduled').update(status='completed')
        self.message_user(request, f'成功完成 {updated} 个面试')
    complete_interviews.short_description = '标记为已完成'
    
    def cancel_interviews(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'成功取消 {updated} 个面试')
    cancel_interviews.short_description = '取消面试'


@admin.register(OfferLetter)
class OfferLetterAdmin(admin.ModelAdmin):
    """Offer信管理后台"""
    list_display = ['get_candidate_name', 'get_position_title', 'salary', 'start_date', 'status', 'valid_until', 'is_expired', 'created_at']
    list_filter = ['status', 'start_date', 'created_at']
    search_fields = ['application__candidate__name', 'application__position__title']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)
    
    actions = ['send_offers', 'withdraw_offers']
    
    def get_candidate_name(self, obj):
        return obj.application.candidate.name
    get_candidate_name.short_description = '候选人'
    get_candidate_name.admin_order_field = 'application__candidate__name'
    
    def get_position_title(self, obj):
        return obj.application.position.title
    get_position_title.short_description = '职位'
    get_position_title.admin_order_field = 'application__position__title'
    
    def is_expired(self, obj):
        from django.utils import timezone
        if obj.valid_until and obj.valid_until < timezone.now().date():
            return "已过期"
        return "有效"
    is_expired.short_description = '有效性'
    
    def send_offers(self, request, queryset):
        updated = queryset.filter(status='draft').update(status='sent')
        self.message_user(request, f'成功发送 {updated} 个Offer')
    send_offers.short_description = '发送Offer'
    
    def withdraw_offers(self, request, queryset):
        updated = queryset.update(status='withdrawn')
        self.message_user(request, f'成功撤回 {updated} 个Offer')
    withdraw_offers.short_description = '撤回Offer'
