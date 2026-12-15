from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


RWANDA_PROVINCES = [
    ('Eastern', 'Eastern Province'),
    ('Kigali', 'Kigali City'),
    ('Northern', 'Northern Province'),
    ('Southern', 'Southern Province'),
    ('Western', 'Western Province'),
]


class FarmerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='farmer_profile')
    phone = models.CharField(max_length=24, blank=True)
    preferred_language = models.CharField(max_length=20, default='English')

    def __str__(self):
        return f'Farmer profile: {self.user.username}'


class SoilTypeReference(models.Model):
    name = models.CharField(max_length=100)
    province = models.CharField(max_length=20, choices=RWANDA_PROVINCES, blank=True)
    district = models.CharField(max_length=80, blank=True)
    texture = models.CharField(max_length=100, blank=True)
    description = models.TextField()
    characteristics = models.TextField(blank=True)
    source_name = models.CharField(max_length=200, blank=True)
    source_url = models.URLField(blank=True)
    reviewed_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['province', 'district', 'name']
        unique_together = [('name', 'province', 'district')]

    def __str__(self):
        return ' · '.join(part for part in [self.name, self.district, self.province] if part)


class FieldSite(models.Model):
    LATITUDE_RANGE = [MinValueValidator(-90), MaxValueValidator(90)]
    LONGITUDE_RANGE = [MinValueValidator(-180), MaxValueValidator(180)]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='fields')
    name = models.CharField(max_length=100)
    province = models.CharField(max_length=20, choices=RWANDA_PROVINCES)
    district = models.CharField(max_length=80)
    sector = models.CharField(max_length=80, blank=True)
    village = models.CharField(max_length=80, blank=True)
    soil_type = models.ForeignKey(SoilTypeReference, on_delete=models.SET_NULL, null=True, blank=True, related_name='fields')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, validators=LATITUDE_RANGE)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, validators=LONGITUDE_RANGE)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['province', 'district', 'name']

    def __str__(self):
        return f'{self.name} · {self.district}'


class Crop(models.Model):
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class CropCycle(models.Model):
    field = models.ForeignKey(FieldSite, on_delete=models.CASCADE, related_name='crop_cycles')
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name='cycles')
    planting_date = models.DateField(null=True, blank=True)
    growth_stage = models.CharField(max_length=100, blank=True)
    minimum_moisture_pct = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text='Set only from a suitable crop/soil reference.',
    )
    threshold_source = models.CharField(max_length=200, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-active', '-planting_date']

    def __str__(self):
        return f'{self.crop} · {self.field}'


class SensorDevice(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('maintenance', 'Maintenance'), ('retired', 'Retired')]
    field = models.ForeignKey(FieldSite, on_delete=models.CASCADE, related_name='sensors')
    device_id = models.CharField(max_length=80, unique=True)
    description = models.CharField(max_length=160, blank=True)
    firmware_version = models.CharField(max_length=40, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    installed_at = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.device_id


class CalibrationRecord(models.Model):
    PARAMETERS = [
        ('moisture', 'Soil moisture'), ('temperature', 'Soil temperature'),
        ('ph', 'pH'), ('ec', 'Electrical conductivity'),
        ('nitrogen', 'Nitrogen (experimental)'), ('phosphorus', 'Phosphorus (experimental)'),
        ('potassium', 'Potassium (experimental)'),
    ]
    CONFIDENCE = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]
    sensor = models.ForeignKey(SensorDevice, on_delete=models.CASCADE, related_name='calibrations')
    parameter = models.CharField(max_length=20, choices=PARAMETERS)
    version = models.CharField(max_length=40)
    valid_from = models.DateField()
    valid_until = models.DateField(null=True, blank=True)
    confidence = models.CharField(max_length=10, choices=CONFIDENCE, default='low')
    method_notes = models.TextField(blank=True)
    reference_source = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-valid_from', 'parameter']
        unique_together = [('sensor', 'parameter', 'version')]

    def __str__(self):
        return f'{self.sensor} · {self.get_parameter_display()} · v{self.version}'


class SoilReading(models.Model):
    QUALITY = [
        ('unreviewed', 'Unreviewed'), ('valid', 'Valid'), ('check', 'Needs checking'),
        ('invalid', 'Invalid'),
    ]
    CONFIDENCE = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]
    field = models.ForeignKey(FieldSite, on_delete=models.CASCADE, related_name='readings')
    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.SET_NULL, null=True, blank=True, related_name='readings')
    sensor = models.ForeignKey(SensorDevice, on_delete=models.SET_NULL, null=True, blank=True, related_name='readings')
    calibration = models.ForeignKey(CalibrationRecord, on_delete=models.SET_NULL, null=True, blank=True, related_name='readings')
    measured_at = models.DateTimeField(default=timezone.now)
    soil_moisture_raw_pct = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(100)])
    soil_moisture_pct = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(100)])
    soil_temperature_c = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    ph = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(14)])
    ec_us_cm = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    nitrogen_mg_kg = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    phosphorus_mg_kg = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    potassium_mg_kg = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    npk_is_experimental = models.BooleanField(default=True, editable=False)
    quality = models.CharField(max_length=12, choices=QUALITY, default='unreviewed')
    confidence = models.CharField(max_length=10, choices=CONFIDENCE, default='low')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-measured_at']

    def __str__(self):
        return f'{self.field} · {self.measured_at:%Y-%m-%d %H:%M}'


class ClimateObservation(models.Model):
    field = models.ForeignKey(FieldSite, on_delete=models.CASCADE, related_name='climate_observations')
    observed_at = models.DateTimeField()
    rainfall_mm = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    air_temperature_c = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    relative_humidity_pct = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    forecast_rainfall_mm = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    forecast_issued_at = models.DateTimeField(null=True, blank=True)
    source = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-observed_at']

    def __str__(self):
        return f'Climate · {self.field} · {self.observed_at:%Y-%m-%d %H:%M}'


class SoilTestReport(models.Model):
    field = models.ForeignKey(FieldSite, on_delete=models.CASCADE, related_name='soil_tests')
    sample_id = models.CharField(max_length=80)
    collected_at = models.DateField()
    laboratory = models.CharField(max_length=160, blank=True)
    ph = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(14)])
    ec_us_cm = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    nitrogen_mg_kg = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    phosphorus_mg_kg = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    potassium_mg_kg = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    nutrient_guidance = models.TextField(blank=True, help_text='Enter only guidance supported by the lab or a qualified agronomist.')
    guidance_source = models.CharField(max_length=200, blank=True)
    report_file = models.FileField(upload_to='soil_reports/', blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-collected_at']
        unique_together = [('field', 'sample_id')]

    def __str__(self):
        return f'{self.sample_id} · {self.field}'


class Recommendation(models.Model):
    STATUS = [
        ('adequate', 'Adequate'), ('watch', 'Watch'),
        ('stress', 'Potential water stress'), ('recheck', 'Recheck data'),
    ]
    CONFIDENCE = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]
    reading = models.OneToOneField(SoilReading, on_delete=models.CASCADE, related_name='recommendation')
    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.SET_NULL, null=True, blank=True, related_name='recommendations')
    status = models.CharField(max_length=12, choices=STATUS)
    summary = models.CharField(max_length=200)
    action_text = models.TextField()
    evidence = models.TextField()
    confidence = models.CharField(max_length=10, choices=CONFIDENCE, default='low')
    rule_version = models.CharField(max_length=40, default='water-status-v1')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_status_display()} · {self.reading.field}'


class CropDiseaseGuide(models.Model):
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='disease_guides')
    name = models.CharField(max_length=140)
    region = models.CharField(max_length=80, blank=True, help_text='Use a broad province or district only when the source supports it.')
    symptoms = models.TextField()
    management_notes = models.TextField()
    source_name = models.CharField(max_length=200)
    source_url = models.URLField()
    reviewed_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['crop__name', 'name', 'region']

    def __str__(self):
        return f'{self.crop}: {self.name}'
