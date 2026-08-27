import os
import sys
from pathlib import Path
from app import create_app
from app.extensions import db
from app.models import User, Building, Inspection, Detection, Alert, ModelVersion

app = create_app('development')

def init_db():
    with app.app_context():
        db.create_all()
        print("Database schema created successfully.")

        if not ModelVersion.query.filter_by(is_active=True).first():
            mv = ModelVersion(
                name="EcoRetro Defect Classifier",
                version="v1.0.0-sdnet",
                architecture="EfficientNet-B0 (PyTorch Transfer Learning)",
                dataset_name="SDNET2018 Benchmark + EcoRetro Val Set",
                accuracy=1.0,
                f1_score=1.0,
                precision=1.0,
                recall=1.0,
                latency_ms=7.57,
                is_active=True,
                artifact_path="models/trained/ecoretro_model.pth",
                notes="Trained on SDNET2018 benchmark concrete cracks on NVIDIA RTX 4080 (CUDA)."
            )
            db.session.add(mv)
            db.session.commit()
            print("Active ModelVersion registered.")

def seed_demo():
    with app.app_context():
        db.create_all()
        user = User.query.filter_by(username='demo_engineer').first()
        if not user:
            user = User(
                username='demo_engineer',
                email='engineer@ecoretro.ai',
                role='Structural Inspector',
                organization='EcoRetro Infrastructure Health Group'
            )
            user.set_password('ecoretro2026')
            db.session.add(user)
            db.session.commit()
            print(f"Created demo user: {user.username} (password: ecoretro2026)")

        b1 = Building.query.filter_by(name='Riverview Commercial Center', user_id=user.id).first()
        if not b1:
            b1 = Building(
                user_id=user.id,
                name='Riverview Commercial Center',
                building_type='Commercial',
                approximate_age=34,
                floors=6,
                address='104 Waterfront Way, Metro District',
                structural_material='Reinforced Concrete Frame',
                leakage_history='frequent',
                vibration_observed=True,
                previous_repairs='Crack sealant applied in 2024 (recurring)',
                notes='Main exterior facade facing vehicular roadway.'
            )
            db.session.add(b1)
            db.session.commit()
            print(f"Created demo building: {b1.name}")

        b2 = Building.query.filter_by(name='Lincoln Academic Hall', user_id=user.id).first()
        if not b2:
            b2 = Building(
                user_id=user.id,
                name='Lincoln Academic Hall',
                building_type='School',
                approximate_age=18,
                floors=4,
                address='450 University Campus Boulevard',
                structural_material='Reinforced Concrete & Masonry',
                leakage_history='minor',
                vibration_observed=False,
                previous_repairs='None',
                notes='South wing classroom block.'
            )
            db.session.add(b2)
            db.session.commit()
            print(f"Created demo building: {b2.name}")

        b3 = Building.query.filter_by(name='Oakwood Residential Tower', user_id=user.id).first()
        if not b3:
            b3 = Building(
                user_id=user.id,
                name='Oakwood Residential Tower',
                building_type='Residential',
                approximate_age=8,
                floors=12,
                address='820 Oakwood Ridge',
                structural_material='Post-Tensioned Reinforced Concrete',
                leakage_history='none',
                vibration_observed=False,
                previous_repairs='None',
                notes='Modern residential high-rise.'
            )
            db.session.add(b3)
            db.session.commit()
            print(f"Created demo building: {b3.name}")

        print("Demo seed complete.")

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'seed':
        seed_demo()
    else:
        init_db()
