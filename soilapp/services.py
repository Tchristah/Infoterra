from datetime import timedelta

from django.utils import timezone

from .models import Recommendation


def update_water_recommendation(reading):
    """Create cautious, traceable first-prototype water guidance."""
    cycle = reading.crop_cycle
    calibration = reading.calibration
    status = 'recheck'
    confidence = 'low'
    summary = 'Check the field data before using guidance'
    action = 'Repeat or review the measurement. This prototype does not control irrigation.'
    evidence = []

    if reading.soil_moisture_pct is None:
        evidence.append('No calibrated soil-moisture value is available.')
    elif reading.quality != 'valid':
        evidence.append(f'Data quality is marked {reading.get_quality_display().lower()}.')
    elif reading.confidence == 'low':
        evidence.append('The reading confidence is low.')
    elif not calibration or calibration.parameter != 'moisture':
        evidence.append('A moisture calibration record is not linked to this reading.')
    elif calibration.valid_from > reading.measured_at.date() or (
        calibration.valid_until and calibration.valid_until < reading.measured_at.date()
    ):
        evidence.append('The linked moisture calibration was not valid on the measurement date.')
    elif calibration.confidence == 'low':
        evidence.append('The linked calibration has low confidence.')
    elif not cycle or cycle.minimum_moisture_pct is None or not cycle.threshold_source.strip():
        evidence.append('A crop cycle with a configured moisture threshold and recorded source is not available.')
    else:
        confidence = 'high' if reading.confidence == 'high' and calibration.confidence == 'high' else 'medium'
        threshold = cycle.minimum_moisture_pct
        moisture = reading.soil_moisture_pct
        climate = reading.field.climate_observations.filter(
            forecast_issued_at__isnull=False,
            forecast_issued_at__gte=timezone.now() - timedelta(hours=12),
        ).first()
        evidence.append(
            f'Calibrated soil moisture is {moisture}% against the configured minimum of {threshold}% for {cycle.crop}.'
        )
        if cycle.threshold_source:
            evidence.append(f'Threshold source recorded as: {cycle.threshold_source}.')
        if climate and climate.forecast_rainfall_mm is not None:
            evidence.append(
                f'Forecast context: {climate.forecast_rainfall_mm} mm rain; issued {climate.forecast_issued_at:%Y-%m-%d %H:%M}.'
            )
        else:
            evidence.append('No current forecast context is available; weather may change the interpretation.')

        if moisture >= threshold:
            status = 'adequate'
            summary = 'Moisture is at or above the configured crop threshold'
            action = 'Continue monitoring. This is a threshold comparison, not a guarantee of crop water sufficiency.'
        elif climate and climate.forecast_rainfall_mm is not None and climate.forecast_rainfall_mm > 0:
            status = 'watch'
            summary = 'Moisture is below the configured threshold; rain is forecast'
            action = 'Monitor the field and reassess after the forecast period. Do not treat a forecast as a guarantee.'
        else:
            status = 'stress'
            summary = 'Moisture is below the configured crop threshold'
            action = 'Inspect the crop and field. Consider irrigation only according to locally validated crop and field guidance.'

    Recommendation.objects.update_or_create(
        reading=reading,
        defaults={
            'crop_cycle': cycle,
            'status': status,
            'summary': summary,
            'action_text': action,
            'evidence': '\n'.join(evidence),
            'confidence': confidence,
            'rule_version': 'water-status-v1',
        },
    )
