"""
Populate MySQL database with test data for API testing
"""
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.user import User, UserRole
from app.models.field import Field
from app.models.soil_health import SoilHealthCard
from app.models.fertilizer_rec import FertilizerRecommendation
from app.models.leaf_scan import LeafScan
from datetime import datetime, date, timedelta
import uuid
import json

def create_test_data():
    """Create test data for API testing"""
    db = SessionLocal()
    
    try:
        print("Creating test users...")
        
        # Create test users
        users = [
            User(
                user_id=str(uuid.uuid4()),
                phone="8431896070",
                name="Swati Patil",
                email="swatipatil3768@gmail.com",
                hashed_password="$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",  # "secret"
                role=UserRole.FARMER,
                language="te",
                village="Bidar",
                mandal="Bidar",
                district="Bidar"
            ),
            User(
                user_id=str(uuid.uuid4()),
                phone="9876543210",
                name="Ramesh Kumar",
                email="ramesh@example.com",
                hashed_password="$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",
                role=UserRole.FARMER,
                language="te",
                village="Vijayawada",
                mandal="Vijayawada",
                district="Krishna"
            ),
            User(
                user_id=str(uuid.uuid4()),
                phone="9876543211",
                name="Agricultural Officer",
                email="officer@example.com",
                hashed_password="$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",
                role=UserRole.OFFICER,
                language="en",
                village="Guntur",
                mandal="Guntur",
                district="Guntur"
            )
        ]
        
        for user in users:
            db.add(user)
        db.commit()
        
        print("Creating test fields...")
        
        # Create test fields
        fields = [
            Field(
                field_id=str(uuid.uuid4()),
                user_id=users[0].user_id,
                field_name="Swati's Paddy Field",
                latitude=16.506,
                longitude=80.648,
                area_ha=2.5,
                village="Bidar",
                mandal="Bidar",
                district="Bidar",
                current_crop="paddy",
                sowing_date=date(2024, 6, 15),
                expected_harvest_date=date(2024, 10, 15)
            ),
            Field(
                field_id=str(uuid.uuid4()),
                user_id=users[1].user_id,
                field_name="Ramesh's Cotton Field",
                latitude=16.519,
                longitude=80.673,
                area_ha=3.0,
                village="Vijayawada",
                mandal="Vijayawada",
                district="Krishna",
                current_crop="cotton",
                sowing_date=date(2024, 7, 1),
                expected_harvest_date=date(2024, 11, 15)
            )
        ]
        
        for field in fields:
            db.add(field)
        db.commit()
        
        print("Creating soil health cards...")
        
        # Create soil health cards
        soil_cards = [
            SoilHealthCard(
                shc_id=str(uuid.uuid4()),
                field_id=fields[0].field_id,
                land_parcel_id="LP001",
                farmer_id=users[0].user_id,
                district="Bidar",
                mandal="Bidar",
                village="Bidar",
                test_date=date(2024, 6, 10),
                lab_name="AP Agricultural Lab",
                sample_id="S001",
                nitrogen_n=20.5,
                phosphorus_p=15.3,
                potassium_k=12.8,
                soil_ph=7.2,
                soil_ec=0.6,
                organic_carbon=0.8,
                soil_texture="clay_loam",
                soil_color="dark_brown",
                water_retention="medium",
                drainage="good",
                fertility_index=65.4,
                recommendations=json.dumps({
                    "nitrogen": "Apply 40kg urea per acre",
                    "phosphorus": "Apply 20kg DAP per acre",
                    "potassium": "Apply 15kg MOP per acre"
                }),
                zreac_compliant=True,
                created_at=datetime.now()
            ),
            SoilHealthCard(
                shc_id=str(uuid.uuid4()),
                field_id=fields[1].field_id,
                land_parcel_id="LP002",
                farmer_id=users[1].user_id,
                district="Krishna",
                mandal="Vijayawada",
                village="Vijayawada",
                test_date=date(2024, 6, 25),
                lab_name="Krishna Agricultural Lab",
                sample_id="S002",
                nitrogen_n=18.2,
                phosphorus_p=22.1,
                potassium_k=18.5,
                soil_ph=6.8,
                soil_ec=0.4,
                organic_carbon=1.2,
                soil_texture="sandy_loam",
                soil_color="brown",
                water_retention="low",
                drainage="excellent",
                fertility_index=72.8,
                recommendations=json.dumps({
                    "nitrogen": "Apply 35kg urea per acre",
                    "phosphorus": "Apply 25kg DAP per acre",
                    "potassium": "Apply 20kg MOP per acre"
                }),
                zreac_compliant=True,
                created_at=datetime.now()
            )
        ]
        
        for card in soil_cards:
            db.add(card)
        db.commit()
        
        print("Creating fertilizer recommendations...")
        
        # Create fertilizer recommendations
        recommendations = [
            FertilizerRecommendation(
                rec_id=str(uuid.uuid4()),
                field_id=fields[0].field_id,
                farmer_id=users[0].user_id,
                land_parcel_id="LP001",
                crop_name="paddy",
                crop_variety="IR64",
                sowing_date=date(2024, 6, 15),
                expected_harvest_date=date(2024, 10, 15),
                area_acres=2.0,
                crop_stage="vegetative",
                season="Kharif",
                nitrogen_kg=40.0,
                phosphorus_kg=20.0,
                potassium_kg=15.0,
                calcium_kg=10.0,
                magnesium_kg=5.0,
                zinc_g=2.0,
                fertilizer_products=json.dumps([
                    {"name": "Urea", "quantity_kg": 87, "cost": 522, "npk": "46-0-0"},
                    {"name": "DAP", "quantity_kg": 43, "cost": 1290, "npk": "18-46-0"},
                    {"name": "MOP", "quantity_kg": 25, "cost": 125, "npk": "0-0-60"}
                ]),
                total_cost=1937.0,
                application_method="broadcasting",
                application_timing=json.dumps([
                    {"stage": "basal", "percentage": 30},
                    {"stage": "tillering", "percentage": 40},
                    {"stage": "panicle_initiation", "percentage": 30}
                ]),
                model_version="1.0.0",
                confidence_score=0.85,
                detailed_advisory="Apply nitrogen in split doses for better uptake. Ensure adequate irrigation during flowering stage.",
                language="te",
                status="pending",
                created_at=datetime.now()
            )
        ]
        
        for rec in recommendations:
            db.add(rec)
        db.commit()
        
        print("Creating leaf scans...")
        
        # Create leaf scans
        leaf_scans = [
            LeafScan(
                scan_id=str(uuid.uuid4()),
                user_id=users[0].user_id,
                field_id=fields[0].field_id,
                image_url="/uploads/leaf_scans/test_leaf_001.jpg",
                image_path="uploads/leaf_scans/test_leaf_001.jpg",
                disease_detected="Bacterial_Blight",
                disease_confidence=75.5,
                is_healthy=False,
                nutrient_deficiency=json.dumps({
                    "nitrogen": 0.65,
                    "zinc": 0.42
                }),
                primary_deficiency="nitrogen",
                disease_advisory="Apply copper-based fungicide. Ensure proper drainage and avoid over-irrigation.",
                nutrient_advisory="Apply urea @ 20kg/acre. Apply zinc sulfate as foliar spray.",
                pesticide_recommendation="Copper hydroxide @ 2g/L + Streptocycline @ 100ppm",
                model_version="1.0.0",
                scan_date=datetime.now(),
                created_at=datetime.now()
            )
        ]
        
        for scan in leaf_scans:
            db.add(scan)
        db.commit()
        
        print("\n✅ Test data created successfully!")
        print(f"Created {len(users)} users")
        print(f"Created {len(fields)} fields")
        print(f"Created {len(soil_cards)} soil health cards")
        print(f"Created {len(recommendations)} fertilizer recommendations")
        print(f"Created {len(leaf_scans)} leaf scans")
        
        print("\n📋 Test User Credentials:")
        print("Phone: 8431896070, Password: secret")
        print("Phone: 9876543210, Password: secret")
        print("Phone: 9876543211, Password: secret (Officer)")
        
    except Exception as e:
        print(f"Error creating test data: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_data()
