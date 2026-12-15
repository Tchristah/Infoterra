# Infoterra

A Django learning prototype for farmer-owned field records, soil readings, laboratory soil tests, and cautious agricultural decision support.

## Scope

The application demonstrates Django models, foreign-key and one-to-one relationships, forms, templates, authentication, and CRUD operations. It does not connect to a physical soil sensor or weather API. Readings and climate information are entered manually for now.

N/P/K values on sensor readings are marked experimental and do not generate fertilizer prescriptions. Nutrient guidance is stored with a lab soil test only when a farmer enters it with a source. Water-status guidance is a transparent rule-based prototype; it requests a recheck when quality, calibration, crop context, or a sourced threshold is missing. It does not operate irrigation equipment.

The reference library includes a small sourced sample. District-level soil statements do not imply that every field in that district has the same soil. Crop-health entries are awareness references, not symptom-based diagnoses or treatment prescriptions.

## Run locally

From this folder, create and activate a virtual environment, then run these commands:

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py load_rwanda_references
    python manage.py createsuperuser
    python manage.py runserver

Open http://127.0.0.1:8000/. Farmers can create their own accounts. The admin account is created locally with createsuperuser; there is no shared default password.

## Main relationships

- User to FarmerProfile: one-to-one.
- User to FieldSite: one-to-many.
- FieldSite to crop cycles, sensor devices, soil readings, climate observations, and lab reports: one-to-many.
- SoilReading to Recommendation: one-to-one.
- Crop to CropDiseaseGuide: one-to-many.

## Reference sources

- Rwanda Soil Information System (RwaSIS): https://rwasis.rab.gov.rw/
- RAB Annual Report 2023-24, including Nyaruguru soil survey: https://www.rab.gov.rw/fileadmin/user_upload/RAB/Publications/Reports/RAB_Annual_2023-24.pdf
- REMA / Republic of Rwanda, Integrated Pest Management in the Lake Victoria Basin in Rwanda: https://www.rema.gov.rw/rema_doc/LVEMP/IPM_Latest%20Version-2.pdf
