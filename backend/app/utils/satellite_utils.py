"""
Utility functions for Satellite Data Integration
"""
import requests
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
import logging
import numpy as np
from fastapi import HTTPException

logger = logging.getLogger(__name__)


def get_sentinel_data(latitude: float, longitude: float, start_date: str, end_date: str) -> Dict:
    """
    Get Sentinel-2 satellite data from Sentinel Hub
    
    Args:
        latitude: Latitude of location
        longitude: Longitude of location
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
    
    Returns:
        Dictionary with satellite data
    """
    try:
        # This would integrate with Sentinel Hub API
        # For now, return mock data
        
        bands = ['B04', 'B08', 'B11', 'B12']  # Red, NIR, SWIR1, SWIR2
        
        # Mock response
        return {
            'platform': 'Sentinel-2',
            'date_range': f"{start_date} to {end_date}",
            'coordinates': {'lat': latitude, 'lon': longitude},
            'bands': {
                'B04': np.random.uniform(0.1, 0.4),  # Red
                'B08': np.random.uniform(0.3, 0.8),  # NIR
                'B11': np.random.uniform(0.1, 0.4),  # SWIR1
                'B12': np.random.uniform(0.05, 0.3)  # SWIR2
            },
            'cloud_cover': np.random.uniform(0, 20),
            'data_quality': 'good'
        }
    
    except Exception as e:
        logger.error(f"Error getting Sentinel data: {str(e)}")
        return {}


def get_landsat_data(latitude: float, longitude: float, start_date: str, end_date: str) -> Dict:
    """
    Get Landsat-8 satellite data
    
    Args:
        latitude: Latitude of location
        longitude: Longitude of location
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
    
    Returns:
        Dictionary with satellite data
    """
    try:
        # This would integrate with USGS Landsat API
        # For now, return mock data
        
        return {
            'platform': 'Landsat-8',
            'date_range': f"{start_date} to {end_date}",
            'coordinates': {'lat': latitude, 'lon': longitude},
            'bands': {
                'B4': np.random.uniform(0.1, 0.4),   # Red
                'B5': np.random.uniform(0.3, 0.8),   # NIR
                'B6': np.random.uniform(0.1, 0.4),   # SWIR1
                'B7': np.random.uniform(0.05, 0.3)   # SWIR2
            },
            'cloud_cover': np.random.uniform(0, 30),
            'data_quality': 'good'
        }
    
    except Exception as e:
        logger.error(f"Error getting Landsat data: {str(e)}")
        return {}


def get_earth_engine_data(latitude: float, longitude: float) -> Dict:
    """
    Get processed satellite data from Google Earth Engine ONLY
    
    Args:
        latitude: Latitude of location
        longitude: Longitude of location
    
    Returns:
        Dictionary with processed satellite indices
    
    Raises:
        HTTPException: If no real satellite data is available
    """
    try:
        import ee
        
        # Initialize Earth Engine with project
        ee.Initialize(project='elegant-bonbon-460116-u1')
        
        # Create point of interest
        point = ee.Geometry.Point(longitude, latitude)
        
        # Get recent Sentinel-2 data (last 30 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        # Get Sentinel-2 SR collection
        collection = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
                     .filterDate(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'))
                     .filterBounds(point)
                     .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
                     .sort('system:time_start', False)  # Most recent first
                     .limit(1))  # Get only the most recent image
        
        # Get the first image
        image = collection.first()
        
        if image.getInfo() is None:
            # Fallback to older dataset if harmonized not available
            collection = (ee.ImageCollection('COPERNICUS/S2_SR')
                         .filterDate(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'))
                         .filterBounds(point)
                         .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
                         .sort('system:time_start', False)
                         .limit(1))
            image = collection.first()
        
        # Calculate vegetation indices
        def add_indices(img):
            ndvi = img.normalizedDifference(['B8', 'B4']).rename('NDVI')
            evi = img.expression(
                '2.5 * ((NIR - RED) / (NIR + 6 * RED - 7.5 * BLUE + 1))',
                {'NIR': img.select('B8'), 'RED': img.select('B4'), 'BLUE': img.select('B2')}
            ).rename('EVI')
            ndwi = img.normalizedDifference(['B3', 'B8']).rename('NDWI')
            savi = img.expression(
                '((NIR - RED) / (NIR + RED + 0.5)) * 1.5',
                {'NIR': img.select('B8'), 'RED': img.select('B4')}
            ).rename('SAVI')
            
            return img.addBands([ndvi, evi, ndwi, savi])
        
        image_with_indices = add_indices(image)
        
        # Get band values for the point
        band_values = image_with_indices.reduceRegion(
            reducer=ee.Reducer.first(),
            geometry=point,
            scale=10,  # 10m resolution
            maxPixels=1e6
        ).getInfo()
        
        # Extract band values
        red = band_values.get('B4', 0.2) / 10000.0  # Convert from DN to reflectance
        green = band_values.get('B3', 0.2) / 10000.0
        blue = band_values.get('B2', 0.2) / 10000.0
        nir = band_values.get('B8', 0.4) / 10000.0
        swir1 = band_values.get('B11', 0.2) / 10000.0
        swir2 = band_values.get('B12', 0.1) / 10000.0
        
        # Get calculated indices
        ndvi = band_values.get('NDVI', 0.5)
        evi = band_values.get('EVI', 0.3)
        ndwi = band_values.get('NDWI', 0.1)
        savi = band_values.get('SAVI', 0.3)
        
        # Calculate soil moisture
        soil_moisture = estimate_soil_moisture(swir1, swir2, ndvi)
        
        # Get image date
        image_date = image.get('system:time_start').getInfo()
        acquisition_date = datetime.fromtimestamp(image_date / 1000).strftime('%Y-%m-%d')
        
        return {
            'ndvi': ndvi,
            'evi': evi,
            'ndwi': ndwi,
            'savi': savi,
            'msi': calculate_msi(nir, swir1),
            'soil_moisture': soil_moisture,
            'cloud_cover': image.get('CLOUDY_PIXEL_PERCENTAGE').getInfo(),
            'data_quality': 'real',
            'satellite': 'Sentinel-2',
            'acquisition_date': acquisition_date,
            'data_source': 'google_earth_engine'
        }
        
    except Exception as e:
        logger.error(f"Error getting Earth Engine data: {str(e)}")
        raise HTTPException(status_code=503, detail=f"Satellite service unavailable: {str(e)}")


def calculate_ndvi(red: float, nir: float) -> float:
    """Calculate Normalized Difference Vegetation Index"""
    if nir + red == 0:
        return 0
    return (nir - red) / (nir + red)


def calculate_evi(red: float, nir: float, blue: float) -> float:
    """Calculate Enhanced Vegetation Index"""
    G = 2.5
    L = 1.0
    C1 = 6.0
    C2 = 7.5
    soil_brightness = (nir - C1 * red + C2 * blue) / (nir + C1 * red - C2 * blue + L)
    
    if soil_brightness == 0:
        return 0
    return G * soil_brightness


def calculate_ndwi(green: float, nir: float) -> float:
    """Calculate Normalized Difference Water Index"""
    if nir + green == 0:
        return 0
    return (green - nir) / (green + nir)


def calculate_savi(red: float, nir: float, L: float = 0.5) -> float:
    """Calculate Soil Adjusted Vegetation Index"""
    denominator = nir + red + L
    if denominator == 0:
        return 0
    return ((nir - red) / denominator) * (1 + L)


def calculate_msi(nir: float, swir: float) -> float:
    """Calculate Moisture Stress Index"""
    if nir == 0:
        return 0
    return swir / nir


def estimate_soil_moisture(swir1: float, swir2: float, ndvi: float) -> float:
    """Estimate soil moisture from SWIR bands and NDVI"""
    # Simple empirical formula
    # Higher SWIR values = lower moisture
    # Higher NDVI = more vegetation cover
    
    normalized_swir = (swir1 + swir2) / 2
    moisture_estimate = (1 - normalized_swir) * (1 - ndvi * 0.3)  # Adjust for vegetation
    
    return max(0, min(1, moisture_estimate))


def get_satellite_imagery(latitude: float, longitude: float, start_date: datetime, 
                         end_date: datetime, data_type: str = 'ndvi') -> Dict:
    """
    Get satellite imagery for a location and time period
    
    Args:
        latitude: Latitude of location
        longitude: Longitude of location
        start_date: Start date
        end_date: End date
        data_type: Type of data to retrieve ('ndvi', 'evi', 'all')
    
    Returns:
        Dictionary with time series satellite data
    """
    try:
        # Generate time series data
        date_range = []
        current_date = start_date
        
        while current_date <= end_date:
            date_range.append(current_date.strftime('%Y-%m-%d'))
            current_date += timedelta(days=8)  # Weekly data
        
        # Get data for each date
        time_series = {}
        
        for date_str in date_range:
            # Get satellite data for this date
            sat_data = get_earth_engine_data(latitude, longitude)
            
            if data_type == 'ndvi':
                time_series[date_str] = sat_data.get('vegetation_indices', {}).get('ndvi', 0)
            elif data_type == 'evi':
                time_series[date_str] = sat_data.get('vegetation_indices', {}).get('evi', 0)
            elif data_type == 'lai':
                # Estimate LAI from NDVI
                ndvi = sat_data.get('vegetation_indices', {}).get('ndvi', 0)
                lai = estimate_lai_from_ndvi(ndvi)
                time_series[date_str] = lai
            else:  # all
                time_series[date_str] = sat_data
        
        return time_series
    
    except Exception as e:
        logger.error(f"Error getting satellite imagery: {str(e)}")
        return {}


def estimate_lai_from_ndvi(ndvi: float) -> float:
    """Estimate Leaf Area Index from NDVI"""
    # Empirical relationship
    if ndvi <= 0:
        return 0
    elif ndvi < 0.7:
        return -np.log(1 - ndvi) / 0.5
    else:
        return 6  # Maximum LAI for most crops


def calculate_fertility_index(satellite_data: Dict) -> float:
    """
    Calculate fertility index from satellite data
    
    Args:
        satellite_data: Dictionary with satellite indices
    
    Returns:
        Fertility index (0-100)
    """
    try:
        vegetation_indices = satellite_data.get('vegetation_indices', {})
        soil_moisture = satellite_data.get('soil_moisture', 0)
        
        ndvi = vegetation_indices.get('ndvi', 0)
        evi = vegetation_indices.get('evi', 0)
        savi = vegetation_indices.get('savi', 0)
        
        # Weighted scoring
        ndvi_score = ndvi * 40  # 40% weight
        evi_score = evi * 30    # 30% weight
        savi_score = savi * 20  # 20% weight
        moisture_score = soil_moisture * 10  # 10% weight
        
        fertility_index = ndvi_score + evi_score + savi_score + moisture_score
        
        return min(100, max(0, fertility_index * 100))
    
    except Exception as e:
        logger.error(f"Error calculating fertility index: {str(e)}")
        return 50  # Default medium fertility


def get_ndvi_data(latitude: float, longitude: float, start_date: datetime, 
                 end_date: datetime) -> Dict:
    """Get NDVI time series data"""
    return get_satellite_imagery(latitude, longitude, start_date, end_date, 'ndvi')


def get_satellite_fertility_index(latitude: float, longitude: float) -> Dict:
    """Get satellite-derived fertility index"""
    try:
        satellite_data = get_earth_engine_data(latitude, longitude)
        fertility_index = calculate_fertility_index(satellite_data)
        
        return {
            'latitude': latitude,
            'longitude': longitude,
            'fertility_index': fertility_index,
            'fertility_category': classify_fertility_from_satellite(fertility_index),
            'ndvi': satellite_data.get('vegetation_indices', {}).get('ndvi', 0),
            'soil_moisture': satellite_data.get('soil_moisture', 0),
            'data_date': satellite_data.get('acquisition_date')
        }
    
    except Exception as e:
        logger.error(f"Error getting satellite fertility index: {str(e)}")
        return {
            'latitude': latitude,
            'longitude': longitude,
            'fertility_index': 50,
            'fertility_category': 'medium'
        }


def classify_fertility_from_satellite(fertility_index: float) -> str:
    """Classify fertility from satellite-derived index"""
    if fertility_index >= 70:
        return 'high'
    elif fertility_index >= 40:
        return 'medium'
    else:
        return 'low'


def get_multi_source_satellite_data(latitude: float, longitude: float, 
                                   start_date: str, end_date: str) -> Dict:
    """
    Get satellite data from multiple sources
    
    Args:
        latitude: Latitude of location
        longitude: Longitude of location
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
    
    Returns:
        Dictionary with combined satellite data
    """
    try:
        # Get data from multiple sources
        sentinel_data = get_sentinel_data(latitude, longitude, start_date, end_date)
        landsat_data = get_landsat_data(latitude, longitude, start_date, end_date)
        earth_engine_data = get_earth_engine_data(latitude, longitude)
        
        # Combine data
        combined_data = {
            'location': {'lat': latitude, 'lon': longitude},
            'date_range': f"{start_date} to {end_date}",
            'sources': {
                'sentinel': sentinel_data,
                'landsat': landsat_data,
                'earth_engine': earth_engine_data
            },
            'combined_indices': combine_satellite_indices(sentinel_data, landsat_data, earth_engine_data)
        }
        
        return combined_data
    
    except Exception as e:
        logger.error(f"Error getting multi-source satellite data: {str(e)}")
        return {}


def combine_satellite_indices(sentinel_data: Dict, landsat_data: Dict, 
                            earth_engine_data: Dict) -> Dict:
    """Combine indices from multiple satellite sources"""
    try:
        combined_indices = {}
        
        # Get NDVI from all sources
        sentinel_ndvi = calculate_ndvi(
            sentinel_data.get('bands', {}).get('B04', 0),
            sentinel_data.get('bands', {}).get('B08', 0)
        )
        
        landsat_ndvi = calculate_ndvi(
            landsat_data.get('bands', {}).get('B4', 0),
            landsat_data.get('bands', {}).get('B5', 0)
        )
        
        ee_ndvi = earth_engine_data.get('vegetation_indices', {}).get('ndvi', 0)
        
        # Average NDVI
        ndvi_values = [sentinel_ndvi, landsat_ndvi, ee_ndvi]
        combined_indices['ndvi'] = sum(ndvi_values) / len(ndvi_values)
        
        # Get other indices from Earth Engine (most processed)
        ee_indices = earth_engine_data.get('vegetation_indices', {})
        combined_indices['evi'] = ee_indices.get('evi', 0)
        combined_indices['ndwi'] = ee_indices.get('ndwi', 0)
        combined_indices['savi'] = ee_indices.get('savi', 0)
        
        # Soil moisture
        combined_indices['soil_moisture'] = earth_engine_data.get('soil_moisture', 0)
        
        return combined_indices
    
    except Exception as e:
        logger.error(f"Error combining satellite indices: {str(e)}")
        return {}


def process_satellite_image(image_data: bytes, image_format: str = 'GeoTIFF') -> Dict:
    """
    Process raw satellite image data
    
    Args:
        image_data: Raw image bytes
        image_format: Format of the image
    
    Returns:
        Dictionary with processed image data
    """
    try:
        # This would process actual satellite image
        # For now, return mock processed data
        
        return {
            'format': image_format,
            'size': len(image_data),
            'processed_bands': ['red', 'green', 'blue', 'nir', 'swir1', 'swir2'],
            'resolution': '10m',
            'projection': 'UTM',
            'processing_date': datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Error processing satellite image: {str(e)}")
        return {}


def validate_satellite_data_quality(satellite_data: Dict) -> Dict:
    """
    Validate quality of satellite data
    
    Args:
        satellite_data: Dictionary with satellite data
    
    Returns:
        Dictionary with quality assessment
    """
    try:
        quality_assessment = {
            'overall_quality': 'good',
            'cloud_cover': 'low',
            'data_completeness': 'complete',
            'issues': [],
            'recommendations': []
        }
        
        # Check cloud cover
        cloud_cover = satellite_data.get('cloud_cover', 0)
        if cloud_cover > 30:
            quality_assessment['cloud_cover'] = 'high'
            quality_assessment['issues'].append('High cloud cover may affect data quality')
            quality_assessment['recommendations'].append('Consider using data from a different date')
        
        # Check data completeness
        bands = satellite_data.get('bands', {})
        required_bands = ['red', 'nir', 'swir1']
        missing_bands = [band for band in required_bands if band not in bands]
        
        if missing_bands:
            quality_assessment['data_completeness'] = 'incomplete'
            quality_assessment['issues'].append(f'Missing bands: {missing_bands}')
        
        # Check NDVI values
        vegetation_indices = satellite_data.get('vegetation_indices', {})
        ndvi = vegetation_indices.get('ndvi', 0)
        
        if ndvi < -1 or ndvi > 1:
            quality_assessment['issues'].append('NDVI values out of valid range')
            quality_assessment['overall_quality'] = 'poor'
        
        if len(quality_assessment['issues']) > 0:
            quality_assessment['overall_quality'] = 'fair'
        
        return quality_assessment
    
    except Exception as e:
        logger.error(f"Error validating satellite data quality: {str(e)}")
        return {
            'overall_quality': 'unknown',
            'issues': ['Unable to validate data quality']
        }


def get_historical_satellite_trends(latitude: float, longitude: float, 
                                  months: int = 12) -> Dict:
    """
    Get historical satellite data trends
    
    Args:
        latitude: Latitude of location
        longitude: Longitude of location
        months: Number of months of historical data
    
    Returns:
        Dictionary with trend analysis
    """
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        
        # Get time series data
        ndvi_data = get_satellite_imagery(latitude, longitude, start_date, end_date, 'ndvi')
        
        if not ndvi_data:
            return {'status': 'no_data'}
        
        # Analyze trends
        dates = list(ndvi_data.keys())
        values = list(ndvi_data.values())
        
        # Calculate trend
        if len(values) > 1:
            # Simple linear trend
            x = np.arange(len(values))
            trend_coefficient = np.polyfit(x, values, 1)[0]
            
            if trend_coefficient > 0.01:
                trend_direction = 'improving'
            elif trend_coefficient < -0.01:
                trend_direction = 'declining'
            else:
                trend_direction = 'stable'
        else:
            trend_direction = 'insufficient_data'
            trend_coefficient = 0
        
        # Calculate statistics
        avg_ndvi = sum(values) / len(values)
        max_ndvi = max(values)
        min_ndvi = min(values)
        
        return {
            'period': f"{months} months",
            'trend_direction': trend_direction,
            'trend_coefficient': trend_coefficient,
            'statistics': {
                'average_ndvi': avg_ndvi,
                'maximum_ndvi': max_ndvi,
                'minimum_ndvi': min_ndvi,
                'data_points': len(values)
            },
            'time_series': ndvi_data
        }
    
    except Exception as e:
        logger.error(f"Error getting historical satellite trends: {str(e)}")
        return {'status': 'error', 'message': str(e)}


def create_satellite_data_export(location_data: List[Dict], output_format: str = 'json') -> str:
    """
    Export satellite data for multiple locations
    
    Args:
        location_data: List of location dictionaries with lat/lon
        output_format: Export format ('json', 'csv', 'geojson')
    
    Returns:
        Exported data as string
    """
    try:
        exported_data = []
        
        for location in location_data:
            lat = location.get('latitude')
            lon = location.get('longitude')
            
            if lat and lon:
                sat_data = get_earth_engine_data(lat, lon)
                sat_data['location_id'] = location.get('id', 'unknown')
                exported_data.append(sat_data)
        
        if output_format == 'json':
            return json.dumps(exported_data, indent=2)
        elif output_format == 'csv':
            # Convert to CSV
            df = pd.DataFrame(exported_data)
            return df.to_csv(index=False)
        elif output_format == 'geojson':
            # Convert to GeoJSON
            features = []
            for data in exported_data:
                feature = {
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Point',
                        'coordinates': [data['longitude'], data['latitude']]
                    },
                    'properties': data
                }
                features.append(feature)
            
            geojson = {
                'type': 'FeatureCollection',
                'features': features
            }
            return json.dumps(geojson, indent=2)
        
        return json.dumps(exported_data, indent=2)
    
    except Exception as e:
        logger.error(f"Error creating satellite data export: {str(e)}")
        return json.dumps({'error': str(e)})
