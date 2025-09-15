from django.urls import path
from . import views

app_name = 'salary'

urlpatterns = [
    path('', views.salary_dashboard, name='dashboard'),
    path('records/', views.salary_record_list, name='record_list'),
    path('records/<int:pk>/', views.salary_record_detail, name='record_detail'),
    path('records/create/', views.salary_record_create, name='record_create'),
    path('records/<int:pk>/edit/', views.salary_record_edit, name='record_edit'),
    path('records/<int:pk>/calculate/', views.salary_record_calculate, name='record_calculate'),
    path('structures/', views.salary_structure_list, name='structure_list'),
    path('structures/<int:pk>/', views.salary_structure_detail, name='structure_detail'),
    path('structures/create/', views.salary_structure_create, name='structure_create'),
    path('structures/<int:pk>/edit/', views.salary_structure_edit, name='structure_edit'),
    path('payments/<int:record_id>/create/', views.salary_payment_create, name='payment_create'),
    path('export/', views.salary_export, name='export'),
    path('statistics/', views.salary_statistics, name='statistics'),
    path('api/chart-data/', views.salary_chart_data, name='chart_data'),
]
