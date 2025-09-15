from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import date, datetime
from .models import JobPosition, Candidate, JobApplication, Interview, OfferLetter
from .forms import JobPositionForm, CandidateForm, JobApplicationForm, InterviewForm, OfferLetterForm
from departments.models import Department


@login_required
def recruitment_dashboard(request):
    """招聘仪表板"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('employees:list')
    
    # 统计数据
    total_positions = JobPosition.objects.filter(status='published').count()
    total_applications = JobApplication.objects.count()
    pending_interviews = Interview.objects.filter(status='scheduled', scheduled_time__gte=timezone.now()).count()
    pending_offers = OfferLetter.objects.filter(status='sent').count()
    
    # 最近的申请
    recent_applications = JobApplication.objects.select_related('candidate', 'position').order_by('-created_at')[:10]
    
    # 即将到来的面试
    upcoming_interviews = Interview.objects.filter(
        status='scheduled',
        scheduled_time__gte=timezone.now()
    ).select_related('application__candidate', 'application__position').order_by('scheduled_time')[:5]
    
    context = {
        'total_positions': total_positions,
        'total_applications': total_applications,
        'pending_interviews': pending_interviews,
        'pending_offers': pending_offers,
        'recent_applications': recent_applications,
        'upcoming_interviews': upcoming_interviews,
    }
    return render(request, 'recruitment/dashboard.html', context)


@login_required
def job_position_list(request):
    """职位列表"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('employees:list')
    
    search = request.GET.get('search', '')
    department_id = request.GET.get('department', '')
    status = request.GET.get('status', '')
    
    positions = JobPosition.objects.all().select_related('department')
    
    if search:
        positions = positions.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(requirements__icontains=search)
        )
    
    if department_id:
        positions = positions.filter(department_id=department_id)
    
    if status:
        positions = positions.filter(status=status)
    
    # 分页
    paginator = Paginator(positions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    departments = Department.objects.filter(is_active=True)
    
    context = {
        'page_obj': page_obj,
        'search': search,
        'department_id': department_id,
        'status': status,
        'departments': departments,
        'status_choices': JobPosition.STATUS_CHOICES,
    }
    return render(request, 'recruitment/position_list.html', context)


@login_required
def job_position_detail(request, pk):
    """职位详情"""
    position = get_object_or_404(JobPosition, pk=pk)
    applications = position.applications.select_related('candidate').order_by('-created_at')
    
    context = {
        'position': position,
        'applications': applications,
    }
    return render(request, 'recruitment/position_detail.html', context)


@login_required
def job_position_create(request):
    """创建职位"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    if request.method == 'POST':
        form = JobPositionForm(request.POST)
        if form.is_valid():
            position = form.save(commit=False)
            position.recruiter = request.user
            position.save()
            messages.success(request, '职位创建成功！')
            return redirect('recruitment:position_detail', pk=position.pk)
    else:
        form = JobPositionForm()
    
    context = {'form': form, 'title': '发布职位'}
    return render(request, 'recruitment/position_form.html', context)


@login_required
def job_position_edit(request, pk):
    """编辑职位"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    position = get_object_or_404(JobPosition, pk=pk)
    
    if request.method == 'POST':
        form = JobPositionForm(request.POST, instance=position)
        if form.is_valid():
            form.save()
            messages.success(request, '职位更新成功！')
            return redirect('recruitment:position_detail', pk=position.pk)
    else:
        form = JobPositionForm(instance=position)
    
    context = {'form': form, 'title': '编辑职位', 'position': position}
    return render(request, 'recruitment/position_form.html', context)


@login_required
def candidate_list(request):
    """候选人列表"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('employees:list')
    
    search = request.GET.get('search', '')
    candidates = Candidate.objects.all()
    
    if search:
        candidates = candidates.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search) |
            Q(current_company__icontains=search) |
            Q(current_position__icontains=search)
        )
    
    # 分页
    paginator = Paginator(candidates, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
    }
    return render(request, 'recruitment/candidate_list.html', context)


@login_required
def candidate_detail(request, pk):
    """候选人详情"""
    candidate = get_object_or_404(Candidate, pk=pk)
    applications = candidate.applications.select_related('position').order_by('-created_at')
    
    context = {
        'candidate': candidate,
        'applications': applications,
    }
    return render(request, 'recruitment/candidate_detail.html', context)


@login_required
def candidate_create(request):
    """创建候选人"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    if request.method == 'POST':
        form = CandidateForm(request.POST, request.FILES)
        if form.is_valid():
            candidate = form.save()
            messages.success(request, '候选人创建成功！')
            return redirect('recruitment:candidate_detail', pk=candidate.pk)
    else:
        form = CandidateForm()
    
    context = {'form': form, 'title': '添加候选人'}
    return render(request, 'recruitment/candidate_form.html', context)


@login_required
def candidate_edit(request, pk):
    """编辑候选人"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    candidate = get_object_or_404(Candidate, pk=pk)
    
    if request.method == 'POST':
        form = CandidateForm(request.POST, request.FILES, instance=candidate)
        if form.is_valid():
            form.save()
            messages.success(request, '候选人信息更新成功！')
            return redirect('recruitment:candidate_detail', pk=candidate.pk)
    else:
        form = CandidateForm(instance=candidate)
    
    context = {'form': form, 'title': '编辑候选人', 'candidate': candidate}
    return render(request, 'recruitment/candidate_form.html', context)


@login_required
def application_list(request):
    """申请列表"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('employees:list')
    
    status = request.GET.get('status', '')
    position_id = request.GET.get('position', '')
    
    applications = JobApplication.objects.select_related('candidate', 'position').order_by('-created_at')
    
    if status:
        applications = applications.filter(status=status)
    
    if position_id:
        applications = applications.filter(position_id=position_id)
    
    # 分页
    paginator = Paginator(applications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    positions = JobPosition.objects.filter(status='published')
    
    context = {
        'page_obj': page_obj,
        'status': status,
        'position_id': position_id,
        'positions': positions,
        'status_choices': JobApplication.STATUS_CHOICES,
    }
    return render(request, 'recruitment/application_list.html', context)


@login_required
def application_detail(request, pk):
    """申请详情"""
    application = get_object_or_404(JobApplication, pk=pk)
    interviews = application.interviews.order_by('-scheduled_time')
    
    context = {
        'application': application,
        'interviews': interviews,
    }
    return render(request, 'recruitment/application_detail.html', context)


@login_required
def application_create(request):
    """创建申请"""
    if request.method == 'POST':
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            application = form.save()
            messages.success(request, '申请提交成功！')
            return redirect('recruitment:application_detail', pk=application.pk)
    else:
        form = JobApplicationForm()
    
    context = {'form': form, 'title': '提交申请'}
    return render(request, 'recruitment/application_form.html', context)


@login_required
def application_edit(request, pk):
    """编辑申请"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    application = get_object_or_404(JobApplication, pk=pk)
    
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, '申请更新成功！')
            return redirect('recruitment:application_detail', pk=application.pk)
    else:
        form = JobApplicationForm(instance=application)
    
    context = {'form': form, 'title': '编辑申请', 'application': application}
    return render(request, 'recruitment/application_form.html', context)


@login_required
def application_status_update(request, pk):
    """更新申请状态"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    application = get_object_or_404(JobApplication, pk=pk)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(JobApplication.STATUS_CHOICES):
            application.status = new_status
            application.reviewer = request.user
            application.save()
            messages.success(request, f'申请状态已更新为: {dict(JobApplication.STATUS_CHOICES)[new_status]}')
        else:
            messages.error(request, '无效的状态')
    
    return redirect('recruitment:application_detail', pk=application.pk)


@login_required
def interview_list(request):
    """面试列表"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('employees:list')
    
    status = request.GET.get('status', '')
    interviews = Interview.objects.select_related('application__candidate', 'application__position').order_by('-scheduled_time')
    
    if status:
        interviews = interviews.filter(status=status)
    
    # 分页
    paginator = Paginator(interviews, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status': status,
        'status_choices': Interview.STATUS_CHOICES,
    }
    return render(request, 'recruitment/interview_list.html', context)


@login_required
def interview_create(request, application_id):
    """创建面试"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    application = get_object_or_404(JobApplication, pk=application_id)
    
    if request.method == 'POST':
        form = InterviewForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.interviewer = request.user
            interview.save()
            
            # 更新申请状态
            application.status = 'interview_scheduled'
            application.save()
            
            messages.success(request, '面试安排成功！')
            return redirect('recruitment:application_detail', pk=application.pk)
    else:
        form = InterviewForm()
    
    context = {'form': form, 'application': application, 'title': '安排面试'}
    return render(request, 'recruitment/interview_form.html', context)


@login_required
def interview_detail(request, pk):
    """面试详情"""
    interview = get_object_or_404(Interview, pk=pk)
    
    context = {'interview': interview}
    return render(request, 'recruitment/interview_detail.html', context)


@login_required
def interview_feedback(request, pk):
    """面试反馈"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    interview = get_object_or_404(Interview, pk=pk)
    
    if request.method == 'POST':
        form = InterviewForm(request.POST, instance=interview)
        if form.is_valid():
            interview = form.save()
            interview.status = 'completed'
            interview.save()
            
            # 更新申请状态
            interview.application.status = 'interviewed'
            interview.application.save()
            
            messages.success(request, '面试反馈提交成功！')
            return redirect('recruitment:interview_detail', pk=interview.pk)
    else:
        form = InterviewForm(instance=interview)
    
    context = {'form': form, 'interview': interview, 'title': '面试反馈'}
    return render(request, 'recruitment/interview_feedback.html', context)


@login_required
def offer_create(request, application_id):
    """创建Offer"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    application = get_object_or_404(JobApplication, pk=application_id)
    
    if hasattr(application, 'offer'):
        messages.error(request, '该申请已有Offer记录')
        return redirect('recruitment:application_detail', pk=application.pk)
    
    if request.method == 'POST':
        form = OfferLetterForm(request.POST)
        if form.is_valid():
            offer = form.save(commit=False)
            offer.application = application
            offer.created_by = request.user
            offer.save()
            
            # 更新申请状态
            application.status = 'offer_sent'
            application.save()
            
            messages.success(request, 'Offer创建成功！')
            return redirect('recruitment:application_detail', pk=application.pk)
    else:
        form = OfferLetterForm()
    
    context = {'form': form, 'application': application, 'title': '发送Offer'}
    return render(request, 'recruitment/offer_form.html', context)


@login_required
def offer_list(request):
    """Offer列表"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('employees:list')
    
    status = request.GET.get('status', '')
    offers = OfferLetter.objects.select_related('application__candidate', 'application__position').order_by('-created_at')
    
    if status:
        offers = offers.filter(status=status)
    
    # 分页
    paginator = Paginator(offers, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status': status,
        'status_choices': OfferLetter.STATUS_CHOICES,
    }
    return render(request, 'recruitment/offer_list.html', context)


@login_required
def offer_detail(request, pk):
    """Offer详情"""
    offer = get_object_or_404(OfferLetter, pk=pk)
    
    context = {'offer': offer}
    return render(request, 'recruitment/offer_detail.html', context)


@login_required
def offer_status_update(request, pk):
    """更新Offer状态"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限执行此操作')
        return redirect('recruitment:dashboard')
    
    offer = get_object_or_404(OfferLetter, pk=pk)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(OfferLetter.STATUS_CHOICES):
            offer.status = new_status
            offer.save()
            
            # 同步更新申请状态
            if new_status == 'accepted':
                offer.application.status = 'hired'
                offer.application.save()
            elif new_status == 'rejected':
                offer.application.status = 'offer_rejected'
                offer.application.save()
            
            messages.success(request, f'Offer状态已更新为: {dict(OfferLetter.STATUS_CHOICES)[new_status]}')
        else:
            messages.error(request, '无效的状态')
    
    return redirect('recruitment:offer_detail', pk=offer.pk)


@login_required
def recruitment_statistics(request):
    """招聘统计"""
    if not request.user.is_staff:
        messages.error(request, '您没有权限查看此页面')
        return redirect('employees:list')
    
    # 职位统计
    position_stats = JobPosition.objects.values('status').annotate(count=Count('id'))
    
    # 申请统计
    application_stats = JobApplication.objects.values('status').annotate(count=Count('id'))
    
    # 面试统计
    interview_stats = Interview.objects.values('status').annotate(count=Count('id'))
    
    # 部门招聘统计
    department_stats = JobPosition.objects.values('department__name').annotate(
        position_count=Count('id'),
        application_count=Count('applications')
    )
    
    context = {
        'position_stats': position_stats,
        'application_stats': application_stats,
        'interview_stats': interview_stats,
        'department_stats': department_stats,
    }
    return render(request, 'recruitment/statistics.html', context)


@login_required
def recruitment_chart_data(request):
    """获取招聘图表数据"""
    # 最近6个月的申请趋势
    from datetime import datetime, timedelta
    from django.db.models import Count
    from django.db.models.functions import TruncMonth
    
    six_months_ago = datetime.now() - timedelta(days=180)
    
    monthly_applications = JobApplication.objects.filter(
        created_at__gte=six_months_ago
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    months = []
    counts = []
    
    for item in monthly_applications:
        months.append(item['month'].strftime('%Y-%m'))
        counts.append(item['count'])
    
    data = {
        'months': months,
        'application_counts': counts,
    }
    
    return JsonResponse(data)
