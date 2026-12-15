from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/login/', views.FarmerLoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('fields/', views.field_list, name='field_list'),
    path('fields/add/', views.field_create, name='field_create'),
    path('fields/<int:pk>/', views.field_detail, name='field_detail'),
    path('fields/<int:pk>/edit/', views.field_update, name='field_update'),
    path('fields/<int:pk>/delete/', views.field_delete, name='field_delete'),
    path('fields/<int:field_pk>/crops/add/', views.crop_cycle_create, name='crop_cycle_create'),
    path('fields/<int:field_pk>/sensors/add/', views.sensor_create, name='sensor_create'),
    path('sensors/<int:sensor_pk>/calibrations/add/', views.calibration_create, name='calibration_create'),
    path('fields/<int:field_pk>/climate/add/', views.climate_create, name='climate_create'),
    path('readings/', views.reading_list, name='reading_list'),
    path('readings/add/', views.reading_create, name='reading_create'),
    path('readings/<int:pk>/', views.reading_detail, name='reading_detail'),
    path('readings/<int:pk>/edit/', views.reading_update, name='reading_update'),
    path('readings/<int:pk>/delete/', views.reading_delete, name='reading_delete'),
    path('reports/', views.report_list, name='report_list'),
    path('reports/add/', views.report_create, name='report_create'),
    path('reports/<int:pk>/', views.report_detail, name='report_detail'),
    path('reports/<int:pk>/edit/', views.report_update, name='report_update'),
    path('reports/<int:pk>/delete/', views.report_delete, name='report_delete'),
    path('reports/<int:pk>/download/', views.report_download, name='report_download'),
    path('soil-library/', views.soil_type_list, name='soil_type_list'),
    path('crop-health/', views.disease_list, name='disease_list'),
]
