from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import (
    CalibrationRecord, ClimateObservation, CropCycle, FieldSite, SensorDevice,
    SoilReading, SoilTestReport,
)


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=False, label='Name')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'email')


class FieldForm(forms.ModelForm):
    class Meta:
        model = FieldSite
        fields = (
            'name', 'province', 'district', 'sector', 'village',
            'soil_type', 'latitude', 'longitude', 'notes',
        )
        widgets = {'notes': forms.Textarea(attrs={'rows': 3})}
        help_texts = {
            'latitude': 'Optional. Decimal degrees.',
            'longitude': 'Optional. Decimal degrees.',
        }


class SoilReadingForm(forms.ModelForm):
    class Meta:
        model = SoilReading
        fields = (
            'field', 'crop_cycle', 'sensor', 'calibration', 'measured_at',
            'soil_moisture_raw_pct', 'soil_moisture_pct', 'soil_temperature_c',
            'ph', 'ec_us_cm', 'nitrogen_mg_kg', 'phosphorus_mg_kg',
            'potassium_mg_kg', 'quality',
            'confidence', 'notes',
        )
        widgets = {
            'measured_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
        help_texts = {
            'soil_moisture_raw_pct': 'Keep the uncorrected sensor value when available.',
            'soil_moisture_pct': 'Enter calibrated moisture only when a valid calibration exists.',
            'nitrogen_mg_kg': 'Experimental sensor reading; do not use as a fertilizer prescription.',
            'phosphorus_mg_kg': 'Experimental sensor reading; do not use as a fertilizer prescription.',
            'potassium_mg_kg': 'Experimental sensor reading; do not use as a fertilizer prescription.',
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.fields['field'].queryset = FieldSite.objects.filter(owner=user)
        self.fields['crop_cycle'].queryset = self.fields['crop_cycle'].queryset.filter(field__owner=user)
        self.fields['sensor'].queryset = self.fields['sensor'].queryset.filter(field__owner=user)
        self.fields['calibration'].queryset = self.fields['calibration'].queryset.filter(sensor__field__owner=user)

    def clean(self):
        cleaned = super().clean()
        field = cleaned.get('field')
        for relation_name, related_field in (
            ('crop_cycle', 'field_id'),
            ('sensor', 'field_id'),
            ('calibration', 'sensor__field_id'),
        ):
            related = cleaned.get(relation_name)
            if field and related:
                related_field_value = related.sensor.field_id if relation_name == 'calibration' else getattr(related, related_field)
                if related_field_value != field.pk:
                    self.add_error(relation_name, 'This item must belong to the selected field.')
        return cleaned


class SoilTestReportForm(forms.ModelForm):
    class Meta:
        model = SoilTestReport
        fields = (
            'field', 'sample_id', 'collected_at', 'laboratory', 'ph', 'ec_us_cm',
            'nitrogen_mg_kg', 'phosphorus_mg_kg', 'potassium_mg_kg',
            'nutrient_guidance', 'guidance_source', 'report_file', 'notes',
        )
        widgets = {
            'collected_at': forms.DateInput(attrs={'type': 'date'}),
            'nutrient_guidance': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['field'].queryset = FieldSite.objects.filter(owner=user)


class CropCycleForm(forms.ModelForm):
    class Meta:
        model = CropCycle
        fields = ('crop', 'planting_date', 'growth_stage', 'minimum_moisture_pct', 'threshold_source', 'active')
        widgets = {'planting_date': forms.DateInput(attrs={'type': 'date'})}


class SensorDeviceForm(forms.ModelForm):
    class Meta:
        model = SensorDevice
        fields = ('device_id', 'description', 'firmware_version', 'status', 'installed_at')
        widgets = {'installed_at': forms.DateInput(attrs={'type': 'date'})}


class ClimateObservationForm(forms.ModelForm):
    class Meta:
        model = ClimateObservation
        fields = (
            'observed_at', 'rainfall_mm', 'air_temperature_c',
            'relative_humidity_pct', 'forecast_rainfall_mm',
            'forecast_issued_at', 'source',
        )
        widgets = {
            'observed_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'forecast_issued_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class CalibrationRecordForm(forms.ModelForm):
    class Meta:
        model = CalibrationRecord
        fields = ('parameter', 'version', 'valid_from', 'valid_until', 'confidence', 'method_notes', 'reference_source')
        widgets = {
            'valid_from': forms.DateInput(attrs={'type': 'date'}),
            'valid_until': forms.DateInput(attrs={'type': 'date'}),
        }

