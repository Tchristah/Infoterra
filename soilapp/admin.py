from django.contrib import admin

from .models import (
    CalibrationRecord,
    ClimateObservation,
    Crop,
    CropCycle,
    CropDiseaseGuide,
    FarmerProfile,
    FieldSite,
    Recommendation,
    SensorDevice,
    SoilReading,
    SoilTestReport,
    SoilTypeReference,
)


@admin.register(FieldSite)
class FieldSiteAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'district', 'province', 'soil_type')
    list_filter = ('province', 'district')
    search_fields = ('name', 'owner__username', 'district')


@admin.register(SoilReading)
class SoilReadingAdmin(admin.ModelAdmin):
    list_display = ('field', 'measured_at', 'soil_moisture_pct', 'quality', 'confidence')
    list_filter = ('quality', 'confidence', 'field__province')
    date_hierarchy = 'measured_at'


@admin.register(SoilTestReport)
class SoilTestReportAdmin(admin.ModelAdmin):
    list_display = ('sample_id', 'field', 'collected_at', 'laboratory')
    search_fields = ('sample_id', 'field__name', 'laboratory')


admin.site.register((
    FarmerProfile, SoilTypeReference, Crop, CropCycle, SensorDevice,
    CalibrationRecord, ClimateObservation, Recommendation, CropDiseaseGuide,
))
