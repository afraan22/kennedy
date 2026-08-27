import os
import click
from app import create_app
from app.extensions import db
from app.models import User, Building, Inspection, Detection, Alert, ModelVersion
from app.services.ai_service import AIService

app = create_app(os.getenv('FLASK_ENV', 'development'))

with app.app_context():
    model_path = app.config.get('MODEL_PATH')
    metadata_path = app.config.get('MODEL_METADATA_PATH')
    AIService.load_model(model_path, metadata_path)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='127.0.0.1', port=5000, debug=True)
