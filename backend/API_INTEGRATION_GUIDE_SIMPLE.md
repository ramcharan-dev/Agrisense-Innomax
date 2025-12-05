# API Integration Guide - Simple Copy-Paste Format

## WEATHER API

### 1. Get Current Weather
- **URL**: `/api/weather/weather/current/{district}/{mandal}`
- **Method**: GET
- **Query Params**: None
- **Example**: `/api/weather/weather/current/NTR/Tiruvuru`

### 2. Get Weather Forecast
- **URL**: `/api/weather/weather/forecast/{district}/{mandal}`
- **Method**: GET
- **Query Params**: `?days=7` (optional, 1-15, default: 7)
- **Example**: `/api/weather/weather/forecast/NTR/Tiruvuru?days=7`

### 3. Get Historical Weather
- **URL**: `/api/weather/weather/historical/{district}/{mandal}`
- **Method**: GET
- **Query Params**: `?start_date=2024-01-01&end_date=2024-01-31`
- **Example**: `/api/weather/weather/historical/NTR/Tiruvuru?start_date=2024-01-01&end_date=2024-01-31`

### 4. Get Rainfall Analysis
- **URL**: `/api/weather/weather/rainfall-analysis/{district}`
- **Method**: GET
- **Query Params**: `?season=Kharif&year=2024` (season: "Rabi" or "Kharif", year: 2020-2024)
- **Example**: `/api/weather/weather/rainfall-analysis/NTR?season=Kharif&year=2024`

### 5. Get Fertilizer Adjustments
- **URL**: `/api/weather/weather/fertilizer-adjustments/{field_id}`
- **Method**: GET
- **Query Params**: None
- **Example**: `/api/weather/weather/fertilizer-adjustments/123e4567-e89b-12d3-a456-426614174000`

### 6. Assess Crop Suitability
- **URL**: `/api/weather/weather/crop-suitability/{district}/{crop_name}`
- **Method**: GET
- **Query Params**: `?season=Kharif` (season: "Rabi" or "Kharif")
- **Example**: `/api/weather/weather/crop-suitability/NTR/rice?season=Kharif`

### 7. Get Disease Alerts
- **URL**: `/api/weather/weather/disease-alerts/{district}/{mandal}`
- **Method**: GET
- **Query Params**: None
- **Example**: `/api/weather/weather/disease-alerts/NTR/Tiruvuru`

---

## IRRIGATION API

### 1. Get Irrigation Advisory
- **URL**: `/api/irrigation/irrigation-advisory`
- **Method**: POST
- **JSON Body**:
```json
{
  "district": "NTR",
  "mandal": "Tiruvuru",
  "crop_type": "paddy",
  "crop_stage": "vegetative",
  "soil_moisture": 45.5,
  "soil_type": "red_soil"
}
```
- **Required Fields**: district, mandal, crop_type, crop_stage
- **Optional Fields**: soil_moisture (default: 50.0), soil_type (default: "red_soil")

### 2. Create Irrigation Schedule
- **URL**: `/api/irrigation/irrigation-schedule`
- **Method**: POST
- **JSON Body**:
```json
{
  "district": "NTR",
  "mandal": "Tiruvuru",
  "crop_type": "paddy",
  "crop_stage": "vegetative",
  "soil_type": "red_soil",
  "area_hectares": 2.5,
  "irrigation_method": "drip"
}
```
- **Required Fields**: district, mandal, crop_type, crop_stage
- **Optional Fields**: soil_type (default: "red_soil"), area_hectares (default: 1.0), irrigation_method (default: "flood")

### 3. Get Crop Irrigation Requirements
- **URL**: `/api/irrigation/irrigation-requirements/{crop_type}`
- **Method**: GET
- **Query Params**: `?soil_type=red_soil&district=NTR&mandal=Tiruvuru` (all optional)
- **Example**: `/api/irrigation/irrigation-requirements/paddy?soil_type=red_soil&district=NTR&mandal=Tiruvuru`

### 4. Get Water Stress Analysis
- **URL**: `/api/irrigation/water-stress-analysis`
- **Method**: GET
- **Query Params**: `?district=NTR&mandal=Tiruvuru&crop_type=paddy&crop_stage=vegetative&soil_moisture=45.5`
- **Required**: district, mandal, crop_type, crop_stage
- **Optional**: soil_moisture (default: 50.0)
- **Example**: `/api/irrigation/water-stress-analysis?district=NTR&mandal=Tiruvuru&crop_type=paddy&crop_stage=vegetative&soil_moisture=45.5`

### 5. Get Irrigation Efficiency
- **URL**: `/api/irrigation/irrigation-efficiency`
- **Method**: GET
- **Query Params**: `?crop_type=paddy&soil_type=red_soil&irrigation_method=drip&area_hectares=2.5`
- **Required**: crop_type
- **Optional**: soil_type (default: "red_soil"), irrigation_method (default: "flood"), area_hectares (default: 1.0)
- **Example**: `/api/irrigation/irrigation-efficiency?crop_type=paddy&soil_type=red_soil&irrigation_method=drip&area_hectares=2.5`

---

## SOIL HEALTH API

### 1. Create Soil Health Card
- **URL**: `/api/soil-health/` (NOTE: Has trailing slash)
- **Method**: POST
- **JSON Body** (Required fields only):
```json
{
  "field_id": "123e4567-e89b-12d3-a456-426614174000",
  "land_parcel_id": "LP001",
  "district": "NTR",
  "mandal": "Tiruvuru",
  "village": "Village1",
  "test_date": "2024-01-15"
}
```
- **Required Fields**: field_id (UUID), land_parcel_id, district, mandal, village, test_date (YYYY-MM-DD)
- **Optional Fields**: farmer_id, survey_number, lab_name, sample_id, nitrogen_n, phosphorus_p, potassium_k, sulphur_s, calcium_ca, magnesium_mg, zinc_zn, boron_b, iron_fe, manganese_mn, copper_cu, ph (0-14), ec, organic_carbon, soil_texture, soil_type, agro_climatic_zone, ndvi (-1 to 1), satellite_date, lab_recommendations
- **Auth**: Requires authentication token

### 2. Get Field Soil Health Cards
- **URL**: `/api/soil-health/field/{field_id}`
- **Method**: GET
- **Query Params**: None
- **Example**: `/api/soil-health/field/123e4567-e89b-12d3-a456-426614174000`
- **Auth**: Requires authentication token

### 3. Get Specific Soil Health Card
- **URL**: `/api/soil-health/{shc_id}`
- **Method**: GET
- **Query Params**: None
- **Example**: `/api/soil-health/123e4567-e89b-12d3-a456-426614174000`
- **Auth**: Requires authentication token

---

## QUICK REFERENCE

**Trailing Slashes:**
- `/api/soil-health/` (POST) - HAS trailing slash
- All others - NO trailing slash

**Date Format:** YYYY-MM-DD

**UUID Format:** 123e4567-e89b-12d3-a456-426614174000

**Content-Type Header:** application/json (for POST requests)

