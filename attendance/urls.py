from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_dashboard, name='dashboard'),
    path('check/', views.check_in_out, name='check_in_out'),
    path('records/', views.attendance_records, name='records'),
    path('leave/', views.leave_application_list, name='leave_list'),
    path('leave/create/', views.leave_application_create, name='leave_create'),
    path('leave/<int:pk>/', views.leave_application_detail, name='leave_detail'),
    path('overtime/', views.overtime_record_list, name='overtime_list'),
    path('overtime/create/', views.overtime_record_create, name='overtime_create'),
    path('overtime/<int:pk>/', views.overtime_record_detail, name='overtime_detail'),
    path('statistics/', views.attendance_statistics, name='statistics'),
    path('api/chart-data/', views.attendance_chart_data, name='chart_data'),
]
