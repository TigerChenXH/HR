from django.urls import path
from . import views

app_name = 'recruitment'

urlpatterns = [
    path('', views.recruitment_dashboard, name='dashboard'),
    
    # 职位管理
    path('positions/', views.job_position_list, name='position_list'),
    path('positions/<int:pk>/', views.job_position_detail, name='position_detail'),
    path('positions/create/', views.job_position_create, name='position_create'),
    path('positions/<int:pk>/edit/', views.job_position_edit, name='position_edit'),
    
    # 候选人管理
    path('candidates/', views.candidate_list, name='candidate_list'),
    path('candidates/<int:pk>/', views.candidate_detail, name='candidate_detail'),
    path('candidates/create/', views.candidate_create, name='candidate_create'),
    path('candidates/<int:pk>/edit/', views.candidate_edit, name='candidate_edit'),
    
    # 申请管理
    path('applications/', views.application_list, name='application_list'),
    path('applications/<int:pk>/', views.application_detail, name='application_detail'),
    path('applications/create/', views.application_create, name='application_create'),
    path('applications/<int:pk>/edit/', views.application_edit, name='application_edit'),
    path('applications/<int:pk>/status/', views.application_status_update, name='application_status_update'),
    
    # 面试管理
    path('interviews/', views.interview_list, name='interview_list'),
    path('interviews/<int:pk>/', views.interview_detail, name='interview_detail'),
    path('interviews/<int:application_id>/create/', views.interview_create, name='interview_create'),
    path('interviews/<int:pk>/feedback/', views.interview_feedback, name='interview_feedback'),
    
    # Offer管理
    path('offers/', views.offer_list, name='offer_list'),
    path('offers/<int:pk>/', views.offer_detail, name='offer_detail'),
    path('offers/<int:application_id>/create/', views.offer_create, name='offer_create'),
    path('offers/<int:pk>/status/', views.offer_status_update, name='offer_status_update'),
    
    # 统计和图表
    path('statistics/', views.recruitment_statistics, name='statistics'),
    path('api/chart-data/', views.recruitment_chart_data, name='chart_data'),
]
