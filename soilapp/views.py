import csv

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import (
    CalibrationRecordForm, ClimateObservationForm, CropCycleForm, FieldForm,
    SensorDeviceForm, SignUpForm, SoilReadingForm, SoilTestReportForm,
)
from .models import (
    CropDiseaseGuide, FieldSite, SensorDevice, SoilReading, SoilTestReport,
    SoilTypeReference,
)
from .services import update_water_recommendation


def home(request):
    return render(request, 'soilapp/home.html')


class FarmerLoginView(LoginView):
    template_name = 'soilapp/login.html'


def signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        user.email = form.cleaned_data['email']
        user.first_name = form.cleaned_data['first_name']
        user.save(update_fields=['email', 'first_name'])
        from .models import FarmerProfile
        FarmerProfile.objects.create(user=user)
        login(request, user)
        messages.success(request, 'Your farmer account is ready.')
        return redirect('dashboard')
    return render(request, 'soilapp/signup.html', {'form': form})


@login_required
def dashboard(request):
    fields = FieldSite.objects.filter(owner=request.user).select_related('soil_type')
    readings = SoilReading.objects.filter(field__owner=request.user).select_related(
        'field', 'crop_cycle__crop', 'recommendation'
    )[:8]
    return render(request, 'soilapp/dashboard.html', {
        'fields': fields,
        'field_count': fields.count(),
        'reading_count': SoilReading.objects.filter(field__owner=request.user).count(),
        'readings': readings,
        'soil_types': SoilTypeReference.objects.count(),
        'disease_guides': CropDiseaseGuide.objects.count(),
    })


@login_required
def field_list(request):
    fields = FieldSite.objects.filter(owner=request.user).select_related('soil_type')
    return render(request, 'soilapp/field_list.html', {'fields': fields})


@login_required
def field_create(request):
    form = FieldForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        field = form.save(commit=False)
        field.owner = request.user
        field.save()
        messages.success(request, 'Field saved.')
        return redirect('field_detail', pk=field.pk)
    return render(request, 'soilapp/field_form.html', {'form': form, 'title': 'Add field'})


@login_required
def field_detail(request, pk):
    field = get_object_or_404(FieldSite.objects.select_related('soil_type'), pk=pk, owner=request.user)
    readings = field.readings.select_related('crop_cycle__crop', 'recommendation')[:10]
    reports = field.soil_tests.all()[:10]
    return render(request, 'soilapp/field_detail.html', {
        'field': field,
        'readings': readings,
        'reports': reports,
        'crop_cycles': field.crop_cycles.select_related('crop').all(),
        'sensors': field.sensors.all(),
    })


@login_required
def field_update(request, pk):
    field = get_object_or_404(FieldSite, pk=pk, owner=request.user)
    form = FieldForm(request.POST or None, instance=field)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Field updated.')
        return redirect('field_detail', pk=field.pk)
    return render(request, 'soilapp/field_form.html', {'form': form, 'title': 'Edit field', 'field': field})


@login_required
def field_delete(request, pk):
    field = get_object_or_404(FieldSite, pk=pk, owner=request.user)
    if request.method == 'POST':
        field.delete()
        messages.success(request, 'Field and its linked records were deleted.')
        return redirect('field_list')
    return render(request, 'soilapp/confirm_delete.html', {
        'object': field, 'cancel_url': 'field_detail', 'cancel_pk': field.pk,
    })


@login_required
def crop_cycle_create(request, field_pk):
    field = get_object_or_404(FieldSite, pk=field_pk, owner=request.user)
    form = CropCycleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        cycle = form.save(commit=False)
        cycle.field = field
        cycle.save()
        messages.success(request, 'Crop cycle saved.')
        return redirect('field_detail', pk=field.pk)
    return render(request, 'soilapp/simple_form.html', {'form': form, 'title': 'Add crop cycle', 'cancel_url': 'field_detail', 'cancel_pk': field.pk})


@login_required
def sensor_create(request, field_pk):
    field = get_object_or_404(FieldSite, pk=field_pk, owner=request.user)
    form = SensorDeviceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        sensor = form.save(commit=False)
        sensor.field = field
        sensor.save()
        messages.success(request, 'Sensor registered.')
        return redirect('field_detail', pk=field.pk)
    return render(request, 'soilapp/simple_form.html', {'form': form, 'title': 'Register sensor', 'cancel_url': 'field_detail', 'cancel_pk': field.pk})


@login_required
def calibration_create(request, sensor_pk):
    sensor = get_object_or_404(SensorDevice, pk=sensor_pk, field__owner=request.user)
    form = CalibrationRecordForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        calibration = form.save(commit=False)
        calibration.sensor = sensor
        calibration.save()
        messages.success(request, 'Calibration record saved.')
        return redirect('field_detail', pk=sensor.field_id)
    return render(request, 'soilapp/simple_form.html', {'form': form, 'title': f'Add calibration · {sensor.device_id}', 'cancel_url': 'field_detail', 'cancel_pk': sensor.field_id})


@login_required
def climate_create(request, field_pk):
    field = get_object_or_404(FieldSite, pk=field_pk, owner=request.user)
    form = ClimateObservationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        climate = form.save(commit=False)
        climate.field = field
        climate.save()
        messages.success(request, 'Climate information saved.')
        return redirect('field_detail', pk=field.pk)
    return render(request, 'soilapp.simple_form.html', {'form': form, 'title': 'Add climate observation', 'cancel_url': 'field_detail', 'cancel_pk': field.pk})


@login_required
def reading_list(request):
    readings = SoilReading.objects.filter(field__owner=request.user).select_related(
        'field', 'crop_cycle__crop', 'recommendation'
    )
    return render(request, 'soilapp/reading_list.html', {'readings': readings})


@login_required
def reading_create(request):
    field_id = request.GET.get('field')
    form = SoilReadingForm(request.POST or None, user=request.user)
    if field_id and request.method != 'POST':
        form.initial['field'] = field_id
    if request.method == 'POST' and form.is_valid():
        reading = form.save()
        update_water_recommendation(reading)
        messages.success(request, 'Soil reading saved. Guidance is cautious and based on available validated context.')
        return redirect('reading_detail', pk=reading.pk)
    return render(request, 'soilapp/reading_form.html', {'form': form, 'title': 'Add soil reading'})


@login_required
def reading_detail(request, pk):
    reading = get_object_or_404(
        SoilReading.objects.select_related(
            'field', 'crop_cycle__crop', 'sensor', 'calibration', 'recommendation'
        ).prefetch_related('field__climate_observations'),
        pk=pk, field__owner=request.user,
    )
    return render(request, 'soilapp/reading_detail.html', {'reading': reading})


@login_required
def reading_update(request, pk):
    reading = get_object_or_404(SoilReading, pk=pk, field__owner=request.user)
    form = SoilReadingForm(request.POST or None, instance=reading, user=request.user)
    if request.method == 'POST' and form.is_valid():
        reading = form.save()
        update_water_recommendation(reading)
        messages.success(request, 'Soil reading updated.')
        return redirect('reading_detail', pk=reading.pk)
    return render(request, 'soilapp/reading_form.html', {'form': form, 'title': 'Edit soil reading'})


@login_required
def reading_delete(request, pk):
    reading = get_object_or_404(SoilReading, pk=pk, field__owner=request.user)
    if request.method == 'POST':
        field_id = reading.field_id
        reading.delete()
        messages.success(request, 'Soil reading deleted.')
        return redirect('field_detail', pk=field_id)
    return render(request, 'soilapp/confirm_delete.html', {
        'object': reading, 'cancel_url': 'reading_detail', 'cancel_pk': reading.pk,
    })


@login_required
def report_list(request):
    reports = SoilTestReport.objects.filter(field__owner=request.user).select_related('field')
    return render(request, 'soilapp/report_list.html', {'reports': reports})


@login_required
def report_create(request):
    form = SoilTestReportForm(request.POST or None, request.FILES or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        report = form.save()
        messages.success(request, 'Laboratory soil test saved.')
        return redirect('report_detail', pk=report.pk)
    return render(request, 'soilapp/report_form.html', {'form': form, 'title': 'Add laboratory soil test'})


@login_required
def report_detail(request, pk):
    report = get_object_or_404(SoilTestReport.objects.select_related('field'), pk=pk, field__owner=request.user)
    return render(request, 'soilapp/report_detail.html', {'report': report})


@login_required
def report_update(request, pk):
    report = get_object_or_404(SoilTestReport, pk=pk, field__owner=request.user)
    form = SoilTestReportForm(request.POST or None, request.FILES or None, instance=report, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Soil test report updated.')
        return redirect('report_detail', pk=report.pk)
    return render(request, 'soilapp/report_form.html', {'form': form, 'title': 'Edit laboratory soil test'})


@login_required
def report_delete(request, pk):
    report = get_object_or_404(SoilTestReport, pk=pk, field__owner=request.user)
    if request.method == 'POST':
        report.delete()
        messages.success(request, 'Soil test report deleted.')
        return redirect('report_list')
    return render(request, 'soilapp/confirm_delete.html', {
        'object': report, 'cancel_url': 'report_detail', 'cancel_pk': report.pk,
    })


@login_required
def report_download(request, pk):
    report = get_object_or_404(SoilTestReport, pk=pk, field__owner=request.user)
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="soil-report-{report.pk}.csv"'
    writer = csv.writer(response)
    writer.writerow(['Field Soil Test Report'])
    writer.writerow(['Sample ID', report.sample_id])
    writer.writerow(['Field', report.field.name])
    writer.writerow(['Location', f'{report.field.district}, {report.field.get_province_display()}'])
    writer.writerow(['Collected', report.collected_at])
    writer.writerow(['Laboratory', report.laboratory])
    writer.writerow([])
    writer.writerow(['Parameter', 'Result', 'Unit'])
    for label, value, unit in [
        ('pH', report.ph, 'pH'),
        ('Electrical conductivity', report.ec_us_cm, 'µS/cm'),
        ('Nitrogen', report.nitrogen_mg_kg, 'mg/kg'),
        ('Phosphorus', report.phosphorus_mg_kg, 'mg/kg'),
        ('Potassium', report.potassium_mg_kg, 'mg/kg'),
    ]:
        writer.writerow([label, value if value is not None else '', unit])
    writer.writerow(['Nutrient guidance', report.nutrient_guidance])
    writer.writerow(['Guidance source', report.guidance_source])
    writer.writerow(['Notes', report.notes])
    return response


def soil_type_list(request):
    references = SoilTypeReference.objects.all()
    return render(request, 'soilapp/soil_type_list.html', {'references': references})


def disease_list(request):
    guides = CropDiseaseGuide.objects.select_related('crop')
    return render(request, 'soilapp/disease_list.html', {'guides': guides})
