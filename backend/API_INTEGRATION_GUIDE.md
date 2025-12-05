# API Integration Guide for Frontend

## Base URL
All endpoints are prefixed with `/api/` unless otherwise specified.

---

## WEATHER API (`/api/weather`)

### 1. Get Current Weather Data
- **URL**: `/api/weather/weather/current/{district}/{mandal}`
- **Method**: `GET`
- **Path Parameters**:
  - `district` (string, required) - District name
  - `mandal` (string, required) - Mandal name
- **Query Parameters**: None
- **Example**: `GET /api/weather/weather/current/NTR/Tiruvuru`

---

### 2. Get Weather Forecast
- **URL**: `/api/weather/weather/forecast/{district}/{mandal}`
- **Method**: `GET`
- **Path Parameters**:
  - `district` (string, required) - District name
  - `mandal` (string, required) - Mandal name
- **Query Parameters**:
  - `days` (integer, optional) - Number of forecast days (default: 7, min: 1, max: 15)
- **Example**: `GET /api/weather/weather/forecast/NTR/Tiruvuru?days=7`

---

### 3. Get Historical Weather Data
- **URL**: `/api/weather/weather/historical/{district}/{mandal}`
- **Method**: `GET`
- **Path Parameters**:
  - `district` (string, required) - District name
  - `mandal` (string, required) - Mandal name
- **Query Parameters**:
  - `start_date` (date, required) - Start date in YYYY-MM-DD format
  - `end_date` (date, required) - End date in YYYY-MM-DD format
- **Example**: `GET /api/weather/weather/historical/NTR/Tiruvuru?start_date=2024-01-01&end_date=2024-01-31`

---

### 4. Get Rainfall Analysis
- **URL**: `/api/weather/weather/rainfall-analysis/{district}`
- **Method**: `GET`
- **Path Parameters**:
  - `district` (string, required) - District name
- **Query Parameters**:
  - `season` (string, required) - Must be either "Rabi" or "Kharif"
  - `year` (integer, required) - Year (min: 2020, max: 2024)
- **Example**: `GET /api/weather/weather/rainfall-analysis/NTR?season=Kharif&year=2024`

---

### 5. Get Weather-Based Fertilizer Adjustments
- **URL**: `/api/weather/weather/fertilizer-adjustments/{field_id}`
- **Method**: `GET`
- **Path Parameters**:
  - `field_id` (string, required) - Field ID
- **Query Parameters**: None
- **Example**: `GET /api/weather/weather/fertilizer-adjustments/123e4567-e89b-12d3-a456-426614174000`

---

### 6. Assess Crop Suitability
- **URL**: `/api/weather/weather/crop-suitability/{district}/{crop_name}`
- **Method**: `GET`
- **Path Parameters**:
  - `district` (string, required) - District name
  - `crop_name` (string, required) - Crop name (e.g., "rice", "wheat")
- **Query Parameters**:
  - `season` (string, required) - Must be either "Rabi" or "Kharif"
- **Example**: `GET /api/weather/weather/crop-suitability/NTR/rice?season=Kharif`

---

### 7. Get Disease Weather Alerts
- **URL**: `/api/weather/weather/disease-alerts/{district}/{mandal}`
- **Method**: `GET`
- **Path Parameters**:
  - `district` (string, required) - District name
  - `mandal` (string, required) - Mandal name
- **Query Parameters**: None
- **Example**: `GET /api/weather/weather/disease-alerts/NTR/Tiruvuru`

---

## IRRIGATION API (`/api/irrigation`)

### 1. Get Irrigation Advisory
- **URL**: `/api/irrigation/irrigation-advisory`
- **Method**: `POST`
- **Path Parameters**: None
- **Query Parameters**: None
- **Request Body (JSON)**:
```json
{
  "district": "string (required)",
  "mandal": "string (required)",
  "crop_type": "string (required)",
  "crop_stage": "string (required)",
  "soil_moisture": "float (optional, default: 50.0)",
  "soil_type": "string (optional, default: 'red_soil')"
}
```
- **Example**:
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

---

### 2. Create Irrigation Schedule
- **URL**: `/api/irrigation/irrigation-schedule`
- **Method**: `POST`
- **Path Parameters**: None
- **Query Parameters**: None
- **Request Body (JSON)**:
```json
{
  "district": "string (required)",
  "mandal": "string (required)",
  "crop_type": "string (required)",
  "crop_stage": "string (required)",
  "soil_type": "string (optional, default: 'red_soil')",
  "area_hectares": "float (optional, default: 1.0)",
  "irrigation_method": "string (optional, default: 'flood')"
}
```
- **Example**:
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

---

### 3. Get Crop Irrigation Requirements
- **URL**: `/api/irrigation/irrigation-requirements/{crop_type}`
- **Method**: `GET`
- **Path Parameters**:
  - `crop_type` (string, required) - Crop type (e.g., "paddy", "cotton")
- **Query Parameters**:
  - `soil_type` (string, optional, default: "red_soil")
  - `district` (string, optional, default: "NTR")
  - `mandal` (string, optional, default: "Tiruvuru")
- **Example**: `GET /api/irrigation/irrigation-requirements/paddy?soil_type=red_soil&district=NTR&mandal=Tiruvuru`

---

### 4. Get Water Stress Analysis
- **URL**: `/api/irrigation/water-stress-analysis`
- **Method**: `GET`
- **Path Parameters**: None
- **Query Parameters**:
  - `district` (string, required)
  - `mandal` (string, required)
  - `crop_type` (string, required)
  - `crop_stage` (string, required)
  - `soil_moisture` (float, optional, default: 50.0)
- **Example**: `GET /api/irrigation/water-stress-analysis?district=NTR&mandal=Tiruvuru&crop_type=paddy&crop_stage=vegetative&soil_moisture=45.5`

---

### 5. Get Irrigation Efficiency Recommendations
- **URL**: `/api/irrigation/irrigation-efficiency`
- **Method**: `GET`
- **Path Parameters**: None
- **Query Parameters**:
  - `crop_type` (string, required)
  - `soil_type` (string, optional, default: "red_soil")
  - `irrigation_method` (string, optional, default: "flood")
  - `area_hectares` (float, optional, default: 1.0)
- **Example**: `GET /api/irrigation/irrigation-efficiency?crop_type=paddy&soil_type=red_soil&irrigation_method=drip&area_hectares=2.5`

---

## SOIL HEALTH API (`/api/soil-health`)

### 1. Create Soil Health Card
- **URL**: `/api/soil-health/`
- **Method**: `POST`
- **Path Parameters**: None
- **Query Parameters**: None
- **Request Body (JSON)** - All fields from `SoilHealthCardBase` plus `field_id`:
```json
{
  "field_id": "UUID (required)",
  "land_parcel_id": "string (required)",
  "farmer_id": "string (optional)",
  "district": "string (required)",
  "mandal": "string (required)",
  "village": "string (required)",
  "survey_number": "string (optional)",
  "test_date": "date YYYY-MM-DD (required)",
  "lab_name": "string (optional)",
  "sample_id": "string (optional)",
  "nitrogen_n": "decimal (optional, >= 0)",
  "phosphorus_p": "decimal (optional, >= 0)",
  "potassium_k": "decimal (optional, >= 0)",
  "sulphur_s": "decimal (optional, >= 0)",
  "calcium_ca": "decimal (optional, >= 0)",
  "magnesium_mg": "decimal (optional, >= 0)",
  "zinc_zn": "decimal (optional, >= 0)",
  "boron_b": "decimal (optional, >= 0)",
  "iron_fe": "decimal (optional, >= 0)",
  "manganese_mn": "decimal (optional, >= 0)",
  "copper_cu": "decimal (optional, >= 0)",
  "ph": "decimal (optional, >= 0, <= 14)",
  "ec": "decimal (optional, >= 0)",
  "organic_carbon": "decimal (optional, >= 0)",
  "soil_texture": "string (optional)",
  "soil_type": "string (optional)",
  "agro_climatic_zone": "string (optional)",
  "ndvi": "decimal (optional, >= -1, <= 1)",
  "satellite_date": "date YYYY-MM-DD (optional)",
  "lab_recommendations": "string (optional)"
}
```
- **Example**:
```json
{
  "field_id": "123e4567-e89b-12d3-a456-426614174000",
  "land_parcel_id": "LP001",
  "farmer_id": "F001",
  "district": "NTR",
  "mandal": "Tiruvuru",
  "village": "Village1",
  "test_date": "2024-01-15",
  "nitrogen_n": 250.5,
  "phosphorus_p": 15.2,
  "potassium_k": 180.0,
  "ph": 6.5,
  "organic_carbon": 0.65
}
```
- **Note**: Requires authentication token in headers

---

### 2. Get Soil Health Cards for Field
- **URL**: `/api/soil-health/field/{field_id}`
- **Method**: `GET`
- **Path Parameters**:
  - `field_id` (UUID, required) - Field ID
- **Query Parameters**: None
- **Example**: `GET /api/soil-health/field/123e4567-e89b-12d3-a456-426614174000`
- **Note**: Requires authentication token in headers

---

### 3. Get Specific Soil Health Card
- **URL**: `/api/soil-health/{shc_id}`
- **Method**: `GET`
- **Path Parameters**:
  - `shc_id` (UUID, required) - Soil Health Card ID
- **Query Parameters**: None
- **Example**: `GET /api/soil-health/123e4567-e89b-12d3-a456-426614174000`
- **Note**: Requires authentication token in headers

---

## IMPORTANT NOTES

1. **Trailing Slashes**: 
   - `/api/soil-health/` (POST) - HAS trailing slash
   - All other endpoints - NO trailing slash

2. **Authentication**: 
   - Soil Health endpoints require authentication token in headers
   - Weather and Irrigation endpoints may or may not require authentication (check with backend team)

3. **Date Format**: 
   - All dates should be in `YYYY-MM-DD` format

4. **UUID Format**: 
   - UUIDs should be in standard UUID format: `123e4567-e89b-12d3-a456-426614174000`

5. **Content-Type**: 
   - POST requests should include `Content-Type: application/json` header

6. **Error Handling**: 
   - All endpoints return standard HTTP status codes
   - Error responses follow format: `{"detail": "error message"}`

