from django.core.management.base import BaseCommand

from soilapp.models import Crop, CropDiseaseGuide, SoilTypeReference

RAB_SOIL_SOURCE = (
    'https://www.rab.gov.rw/fileadmin/user_upload/RAB/Publications/Reports/'
    'RAB_Annual_2023-24.pdf'
)
REMA_CROP_SOURCE = 'https://www.rema.gov.rw/rema_doc/LVEMP/IPM_Latest%20Version-2.pdf'
RWANDA_SOIL_SOURCE = 'https://www.minagri.gov.rw/fileadmin/user_upload/Minagri/Publications/Policies_and_strategies/Rwanda_Irrigation_Master_Plan.pdf'


class Command(BaseCommand):
    help = 'Load a small, sourced Rwanda soil and crop-health reference set.'

    def handle(self, *args, **options):
        soil_groups = [
            ('Ultisols', 'Argillic B horizon; reported as about 29% of Rwanda soils in the cited plan. A national-scale summary, not a field classification.'),
            ('Inceptisols', 'Cambic B horizons; reported as about 25% of Rwanda soils in the cited plan. A national-scale summary, not a field classification.'),
            ('Oxisols', 'Highly weathered soils with an oxic horizon; reported as about 18% in the cited plan. Properties vary by location.'),
            ('Entisols', 'Recently developed soil layers; reported as about 10% in the cited plan.'),
            ('Alfisols', 'Soils with a special argillic B horizon; reported as about 6% in the cited plan.'),
            ('Mollisols', 'Grouped among other major soil types in the national plan; see the cited source and local soil survey for classification details.'),
            ('Histosols', 'Organic soils mentioned in the national plan, including swampy valley-floor settings.'),
            ('Vertisols', 'The national plan notes these in valley bottoms, marshlands and wetlands, including areas in Eastern Rwanda; drainage context matters.'),
            ('Andisols', 'The national plan identifies these in high-elevation volcanic areas, including the Birunga region.'),
        ]
        for name, description in soil_groups:
            SoilTypeReference.objects.update_or_create(
                name=name,
                province='',
                district='',
                defaults={
                    'description': description,
                    'characteristics': 'Broad reference only. Confirm the soil unit and field properties with a local survey or soil test.',
                    'source_name': 'MINAGRI / RAB, Rwanda Irrigation Master Plan',
                    'source_url': RWANDA_SOIL_SOURCE,
                },
            )
        soil, _ = SoilTypeReference.objects.update_or_create(
            name='Oxisol soil survey reference',
            province='Southern',
            district='Nyaruguru',
            defaults={
                'texture': 'See the linked district survey for mapped variation',
                'description': (
                    'RAB reports Oxisols as predominant in its Nyaruguru district '
                    'survey, describing the surveyed soils as acidic and high in iron. '
                    'This is a district-level reference, not a diagnosis of an individual field.'
                ),
                'characteristics': (
                    'The survey report notes nutrient limitations in the studied area. '
                    'Use a field soil test and the full survey before deciding on amendments.'
                ),
                'source_name': 'RAB Annual Report 2023-24, Nyaruguru soil survey',
                'source_url': RAB_SOIL_SOURCE,
            },
        )
        crop_diseases = [
            ('Maize', 'Maize streak', 'Eastern, Southern, Northern and Western', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists resistant varieties, cultural practices and push-pull as general maize protection practices; confirm a diagnosis and local advice before action.'),
            ('Rice', 'Rice blast', 'Eastern, Southern, Western and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists resistant varieties, cultural practices and fungicide use among crop-level options. Confirm local diagnosis and current extension guidance before treatment.'),
            ('Potato', 'Late blight', 'Eastern, Southern, Western and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists resistant varieties, cultural practices and rotation among potato protection options. Confirm local diagnosis and current extension guidance before treatment.'),
            ('Potato', 'Bacterial wilt', 'Eastern, Southern, Western and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists resistant varieties, cultural practices and rotation among potato protection options. Confirm local diagnosis and current extension guidance before treatment.'),
            ('Cassava', 'Cassava mosaic disease', 'Eastern, Southern, Northern and Western', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists resistant varieties, cultural practices and removal of diseased plants. Confirm diagnosis with extension support.'),
            ('Banana', 'Banana bacterial wilt', 'Eastern, Southern, Western and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists good cultural practices and clean planting material among general banana protection practices. Confirm local guidance before action.'),
            ('Coffee', 'Coffee leaf rust', 'Eastern, Southern, Northern and Western', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists cultural practices among crop-level options. Seek current local extension guidance before considering chemical control.'),
            ('Tomato', 'Late blight', 'Eastern, Southern, Western, Northern and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists fungicide examples in its crop table; confirm diagnosis and follow current local safety and extension guidance before treatment.'),
            ('Tomato', 'Early blight', 'Eastern, Southern, Western, Northern and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists fungicide examples in its crop table; confirm diagnosis and follow current local safety and extension guidance before treatment.'),
            ('Banana', 'Fusarium wilt', 'Eastern, Southern, Western and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists crop rotation and clean suckers planted on clean sites among general banana protection practices. Confirm local extension guidance.'),
            ('Coffee', 'Coffee berry disease', 'Eastern, Southern, Northern and Western', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists cultural practices among crop-level options. Seek current local extension guidance before considering chemical control.'),
            ('Beans', 'Angular leaf spot', 'Eastern, Southern, Western, Northern and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists resistant varieties, clean seed and cultural practices as general bean protection practices. Confirm a diagnosis and local advice.'),
            ('Beans', 'Anthracnose', 'Eastern, Southern, Western, Northern and Kigali', 'The cited Rwanda IPM table names the condition but does not describe diagnostic symptoms.', 'The source lists resistant varieties, clean seed and cultural practices as general bean protection practices. Confirm a diagnosis and local advice.'),
        ]
        for name in sorted({item[0] for item in crop_diseases}):
            Crop.objects.get_or_create(name=name)
        for crop_name, disease_name, region, symptoms, guidance in crop_diseases:
            crop = Crop.objects.get(name=crop_name)
            CropDiseaseGuide.objects.update_or_create(
                crop=crop, name=disease_name, region=region,
                defaults={
                    'symptoms': symptoms,
                    'management_notes': guidance,
                    'source_name': 'REMA / Republic of Rwanda, Integrated Pest Management in the Lake Victoria Basin in Rwanda',
                    'source_url': REMA_CROP_SOURCE,
                },
            )
        self.stdout.write(self.style.SUCCESS(
            f'Loaded {len(soil_groups) + 1} soil references and {len(crop_diseases)} crop-health entries. Field readings were not seeded.'
        ))
