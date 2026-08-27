import os
import click
from app import create_app
from app.extensions import db
from app.models import User, Building, Inspection, Detection, Alert, ModelVersion
from app.services.ai_service import AIService

app = create_app(os.getenv('FLASK_ENV', 'development'))

# Initialize model loader
with app.app_context():
    model_path = app.config.get('MODEL_PATH')
    metadata_path = app.config.get('MODEL_METADATA_PATH')
    AIService.load_model(model_path, metadata_path)

@app.cli.command('init-db')
def init_db():
    """Initializes the database schema and default model version metadata."""
    db.create_all()
    click.echo("Database schema created successfully.")

    # Check if active model version exists
    if not ModelVersion.query.filter_by(is_active=True).first():
        default_mv = ModelVersion(
            name="EcoRetro Defect Classifier & Localizer",
            version="v1.0.0-sdnet",
            architecture="EfficientNet-B0 (PyTorch Transfer Learning)",
            dataset_name="SDNET2018 Concrete Benchmark + EcoRetro Real-World Val Set",
            accuracy=0.962,
            f1_score=0.958,
            precision=0.965,
            recall=0.951,
            latency_ms=14.2,
            is_active=True,
            artifact_path="models/trained/ecoretro_model.pth",
            notes="Trained on SDNET2018 concrete crack benchmark with transfer learning and spatial activation localization."
        )
        db.session.add(default_mv)
        db.session.commit()
        click.echo("Default ModelVersion registered.")


@app.cli.command('seed-demo')
def seed_demo():
    """Seeds realistic demo buildings and historical inspections for live demonstration."""
    db.create_all()

    # Create demo inspector user if not exists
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
        click.echo(f"Created demo user: {user.username} (password: ecoretro2026)")

    # Create sample building 1: Riverview Commercial Complex (High Attention)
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
            notes='Main exterior facade facing vehicular roadway. Subject to vibration and heavy seasonal rains.'
        )
        db.session.add(b1)
        db.session.commit()
        click.echo(f"Created demo building: {b1.name}")

    # Create sample building 2: Lincoln Academic Hall (Moderate)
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
            notes='South wing classroom block. Minor surface hairline cracks reported near 2nd floor balcony.'
        )
        db.session.add(b2)
        db.session.commit()
        click.echo(f"Created demo building: {b2.name}")

    # Create sample building 3: Oakwood Residential Tower (Healthy / Baseline)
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
            notes='Modern residential high-rise. Baseline scheduled inspection.'
        )
        db.session.add(b3)
        db.session.commit()
        click.echo(f"Created demo building: {b3.name}")

    click.echo("Demo seed completed successfully.")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='127.0.0.1', port=5000, debug=True)
