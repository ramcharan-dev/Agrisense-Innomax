# Satellite API Integration Setup Guide

## Overview
This guide helps you set up real-time satellite data integration for the fertilizer advisory system.

## Available Satellite APIs

### 1. Google Earth Engine (Recommended - Free for Research)
**Best for:** Processed data, historical archives, easy integration

**Setup Steps:**
1. Go to [Google Earth Engine](https://earthengine.google.com/)
2. Sign up with Google account
3. Request access (usually approved within 24-48 hours)
4. Create service account (optional but recommended)
5. Set environment variables:
   ```bash
   export GEE_SERVICE_ACCOUNT_EMAIL="your-service-account@your-project.iam.gserviceaccount.com"
   export GEE_SERVICE_ACCOUNT_KEY="/path/to/service-account-key.json"
   ```

**Features:**
- Free for research/education use
- 40+ years of satellite data
- Pre-processed NDVI, EVI, etc.
- Cloud-based processing
- Python API available

### 2. Sentinel Hub (Free Tier Available)
**Best for:** Real-time Sentinel-2 data, high-resolution imagery

**Setup Steps:**
1. Register at [Sentinel Hub](https://www.sentinel-hub.com/)
2. Create free account (30,000 requests/month)
3. Create OAuth client:
   - Go to Dashboard → User Settings → OAuth clients
   - Create new client
   - Note Client ID and Client Secret
4. Set environment variables:
   ```bash
   export SENTINEL_HUB_CLIENT_ID="your-client-id"
   export SENTINEL_HUB_CLIENT_SECRET="your-client-secret"
   ```

**Features:**
- Real-time Sentinel-2 data (5-day revisit)
- 10m, 20m, 60m resolution options
- Custom evalscripts
- RESTful API

### 3. USGS Landsat (Completely Free)
**Best for:** Historical Landsat data, raw imagery access

**Setup Steps:**
1. Register at [USGS EarthExplorer](https://earthexplorer.usgs.gov/)
2. Create account
3. Generate API key:
   - Go to Profile → API Access
   - Request API key
4. Set environment variables:
   ```bash
   export USGS_API_KEY="your-api-key"
   export USGS_USERNAME="your-username"
   export USGS_PASSWORD="your-password"
   ```

**Features:**
- Completely free
- Landsat 8/9 data (30m resolution)
- 16-day revisit time
- Raw band data

## Installation Requirements

Install required packages:
```bash
pip install earthengine-api rasterio requests
pip install sentinelhub  # Optional for Sentinel Hub
```

For Google Earth Engine authentication:
```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

## Quick Start

### 1. Test Google Earth Engine
```python
from app.utils.real_satellite_utils import GoogleEarthEngineAPI

gee = GoogleEarthEngineAPI()
if gee.authenticate():
    data = gee.get_ndvi_data(16.5062, 80.6480, "2024-01-01", "2024-01-31")
    print(f"NDVI data: {data}")
```

### 2. Test Sentinel Hub
```python
from app.utils.real_satellite_utils import SentinelHubAPI

sentinel = SentinelHubAPI()
data = sentinel.get_sentinel2_data(16.5062, 80.6480, "2024-01-01", "2024-01-31")
print(f"Sentinel data: {data}")
```

### 3. Use All APIs Together
```python
from app.utils.real_satellite_utils import RealSatelliteIntegrator

integrator = RealSatelliteIntegrator()
data = integrator.get_real_satellite_data(16.5062, 80.6480, "2024-01-01", "2024-01-31")
print(f"Available sources: {list(data.keys())}")
```

## Environment Configuration

Create `.env` file in project root:
```bash
# Google Earth Engine
GEE_SERVICE_ACCOUNT_EMAIL="your-service-account@project.iam.gserviceaccount.com"
GEE_SERVICE_ACCOUNT_KEY="/path/to/key.json"

# Sentinel Hub
SENTINEL_HUB_CLIENT_ID="your-client-id"
SENTINEL_HUB_CLIENT_SECRET="your-client-secret"

# USGS Landsat
USGS_API_KEY="your-api-key"
USGS_USERNAME="your-username"
USGS_PASSWORD="your-password"
```

## Integration with Existing API

Replace mock functions in `satellite_utils.py`:

```python
# Replace this:
def get_earth_engine_data(latitude, longitude):
    # Mock data...
    return mock_data

# With this:
def get_earth_engine_data(latitude, longitude):
    from app.utils.real_satellite_utils import RealSatelliteIntegrator
    integrator = RealSatelliteIntegrator()
    real_data = integrator.get_real_satellite_data(latitude, longitude, 
                                                   start_date, end_date)
    return real_data.get('google_earth_engine', {})
```

## Data Sources Comparison

| API | Cost | Resolution | Update Frequency | Data Types |
|-----|------|------------|------------------|------------|
| Google Earth Engine | Free (research) | 10m-30m | Daily | Processed indices |
| Sentinel Hub | Free tier | 10m-60m | 5 days | Raw bands + processed |
| USGS Landsat | Free | 30m | 16 days | Raw bands |

## Recommended Setup

**For Development:** Start with Google Earth Engine (easiest setup)

**For Production:** Use Sentinel Hub for real-time data + GEE for historical analysis

**For Cost Optimization:** USGS Landsat (completely free)

## Troubleshooting

### Google Earth Engine Issues
- "EE seems to be disabled" → Run `earthengine authenticate` in terminal
- "Insufficient permissions" → Check service account permissions
- "Quota exceeded" → Wait for quota reset (monthly)

### Sentinel Hub Issues
- "401 Unauthorized" → Check client credentials
- "429 Too Many Requests" → Rate limited, wait and retry
- "No data found" → Check cloud cover settings and date range

### USGS Landsat Issues
- "Authentication failed" → Verify username/password
- "No scenes found" → Expand search area or date range
- "API key invalid" → Generate new API key

## Next Steps

1. **Choose your primary API** (recommend Google Earth Engine to start)
2. **Set up authentication** following the steps above
3. **Test integration** with provided code examples
4. **Update existing satellite utils** to use real data
5. **Monitor usage** and costs (especially Sentinel Hub)

## Support

- Google Earth Engine: https://developers.google.com/earth-engine
- Sentinel Hub: https://www.sentinel-hub.com/docs/
- USGS: https://earthexplorer.usgs.gov/

## Data Privacy Note

All satellite data sources provide anonymized, aggregated data. No personal or private information is collected or processed.
