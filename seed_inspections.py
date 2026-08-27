import os
import shutil
import json
from datetime import datetime, timezone, timedelta
from app import create_app
from app.extensions import db
from app.models import User, Building, Inspection, Detection, Alert
from app.services.image_quality import ImageQualityAssessor
from app.services.ai_service import AIService
from app.services.risk_engine import RiskEngine
from app.services.change_detection import ChangeDetectionService
from app.services.alert_service import AlertService

app = create_app('development')

def seed_inspections():
    with app.app_context():
        user = User.query.filter_by(username='demo_engineer').first()
        if not user:
            print("Demo user not found. Run manage.py seed first.")
            return

        b1 = Building.query.filter_by(name='Riverview Commercial Center', user_id=user.id).first()
        b2 = Building.query.filter_by(name='Lincoln Academic Hall', user_id=user.id).first()

        upload_folder = app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)

        # Clear previous demo inspections if any
        Inspection.query.filter_by(user_id=user.id).delete()
        Alert.query.filter_by(user_id=user.id).delete()
        db.session.commit()

        # -------------------------------------------------------------
        # Riverview Commercial Center: Inspection 1 (60 days ago)
        # Moderate crack detected
        # -------------------------------------------------------------
        src_img1 = 'data/sdnet2018/train/crack/sdnet_train_crack_0001.jpg'
        if os.path.exists(src_img1):
            dst_name1 = f"insp_{b1.id}_baseline.jpg"
            dst_path1 = os.path.join(upload_folder, dst_name1)
            shutil.copyfile(src_img1, dst_path1)

            q_eval1 = ImageQualityAssessor.evaluate(dst_path1)
            ai_res1 = AIService.analyze_image(dst_path1, upload_folder, quality_score=q_eval1['score'])
            
            risk_res1 = RiskEngine.calculate_risk(
                ai_defect_detected=True,
                primary_defect='Crack',
                ai_confidence=0.88,
                detections=ai_res1['detections'],
                image_quality_score=q_eval1['score'],
                building_age=b1.approximate_age,
                building_type=b1.building_type,
                leakage_history=b1.leakage_history,
                vibration_observed=b1.vibration_observed,
                previous_repairs=b1.previous_repairs,
                temporal_status='NEW'
            )

            insp1 = Inspection(
                building_id=b1.id,
                user_id=user.id,
                title="Baseline Structural Screening",
                location_tag="North Exterior Facade - Lower Section",
                raw_image_filename=dst_name1,
                annotated_image_filename=ai_res1['annotated_image_filename'],
                heatmap_filename=ai_res1['heatmap_filename'],
                image_quality_status=q_eval1['status'],
                image_quality_score=q_eval1['score'],
                image_quality_details_json=json.dumps(q_eval1['metrics']),
                ai_confidence=0.88,
                defect_detected=True,
                primary_defect="Crack",
                ai_metadata_json=json.dumps(ai_res1['ai_metadata']),
                preliminary_risk_score=54,
                concern_level="ELEVATED",
                recommendation="RETROFIT REVIEW RECOMMENDED",
                explanation_json=json.dumps(risk_res1['explanation']),
                questionnaire_json=json.dumps({'water_leakage': b1.leakage_history, 'vibrations': True}),
                temporal_status="NEW",
                created_at=datetime.now(timezone.utc) - timedelta(days=60)
            )
            db.session.add(insp1)
            db.session.flush()

            # Localized detections
            for det in ai_res1['detections']:
                bbox = det.get('bbox', [0, 0, 0, 0])
                d = Detection(
                    inspection_id=insp1.id,
                    defect_type=det['defect_type'],
                    confidence=det['confidence'],
                    bbox_x1=bbox[0] if bbox else None,
                    bbox_y1=bbox[1] if bbox else None,
                    bbox_x2=bbox[2] if bbox else None,
                    bbox_y2=bbox[3] if bbox else None,
                    area_pixels=det.get('area_pixels'),
                    severity='moderate'
                )
                db.session.add(d)

            db.session.commit()

            # -------------------------------------------------------------
            # Riverview Commercial Center: Inspection 2 (Today)
            # Severe crack progression + alert triggered
            # -------------------------------------------------------------
            src_img2 = 'data/sdnet2018/train/crack/sdnet_train_crack_0005.jpg'
            dst_name2 = f"insp_{b1.id}_current.jpg"
            dst_path2 = os.path.join(upload_folder, dst_name2)
            shutil.copyfile(src_img2, dst_path2)

            q_eval2 = ImageQualityAssessor.evaluate(dst_path2)
            ai_res2 = AIService.analyze_image(dst_path2, upload_folder, quality_score=q_eval2['score'])

            risk_res2 = RiskEngine.calculate_risk(
                ai_defect_detected=True,
                primary_defect='Crack',
                ai_confidence=0.96,
                detections=ai_res2['detections'],
                image_quality_score=q_eval2['score'],
                building_age=b1.approximate_age,
                building_type=b1.building_type,
                leakage_history='severe',
                vibration_observed=True,
                previous_repairs=b1.previous_repairs,
                reported_recurrence=True,
                temporal_status='POTENTIAL INCREASE'
            )

            insp2 = Inspection(
                building_id=b1.id,
                user_id=user.id,
                title="Follow-up Re-Screening #2",
                location_tag="North Exterior Facade - Lower Section",
                raw_image_filename=dst_name2,
                annotated_image_filename=ai_res2['annotated_image_filename'],
                heatmap_filename=ai_res2['heatmap_filename'],
                image_quality_status=q_eval2['status'],
                image_quality_score=q_eval2['score'],
                image_quality_details_json=json.dumps(q_eval2['metrics']),
                ai_confidence=0.96,
                defect_detected=True,
                primary_defect="Crack",
                ai_metadata_json=json.dumps(ai_res2['ai_metadata']),
                preliminary_risk_score=78,
                concern_level="HIGH",
                recommendation="PROFESSIONAL INSPECTION REQUIRED",
                explanation_json=json.dumps(risk_res2['explanation']),
                questionnaire_json=json.dumps({'water_leakage': 'severe', 'vibrations': True, 'recurrence': True}),
                temporal_status="POTENTIAL INCREASE",
                previous_inspection_id=insp1.id,
                created_at=datetime.now(timezone.utc)
            )
            db.session.add(insp2)
            db.session.flush()

            for det in ai_res2['detections']:
                bbox = det.get('bbox', [0, 0, 0, 0])
                d = Detection(
                    inspection_id=insp2.id,
                    defect_type=det['defect_type'],
                    confidence=det['confidence'],
                    bbox_x1=bbox[0] if bbox else None,
                    bbox_y1=bbox[1] if bbox else None,
                    bbox_x2=bbox[2] if bbox else None,
                    bbox_y2=bbox[3] if bbox else None,
                    area_pixels=det.get('area_pixels'),
                    severity='severe'
                )
                db.session.add(d)

            db.session.commit()
            AlertService.evaluate_inspection_alerts(insp2, user.id)

        # -------------------------------------------------------------
        # Lincoln Academic Hall: Inspection 1 (Intact Surface)
        # -------------------------------------------------------------
        src_img3 = 'data/sdnet2018/train/intact/sdnet_train_intact_0001.jpg'
        if os.path.exists(src_img3):
            dst_name3 = f"insp_{b2.id}_intact.jpg"
            dst_path3 = os.path.join(upload_folder, dst_name3)
            shutil.copyfile(src_img3, dst_path3)

            q_eval3 = ImageQualityAssessor.evaluate(dst_path3)
            ai_res3 = AIService.analyze_image(dst_path3, upload_folder, quality_score=q_eval3['score'])

            risk_res3 = RiskEngine.calculate_risk(
                ai_defect_detected=False,
                primary_defect='Intact Surface',
                ai_confidence=0.98,
                detections=[],
                image_quality_score=q_eval3['score'],
                building_age=b2.approximate_age,
                building_type=b2.building_type,
                leakage_history=b2.leakage_history,
                vibration_observed=False,
                previous_repairs='None',
                temporal_status='NEW'
            )

            insp3 = Inspection(
                building_id=b2.id,
                user_id=user.id,
                title="Annual Facade Baseline Screening",
                location_tag="South Wing Balcony Wall",
                raw_image_filename=dst_name3,
                annotated_image_filename=ai_res3['annotated_image_filename'],
                heatmap_filename=ai_res3['heatmap_filename'],
                image_quality_status=q_eval3['status'],
                image_quality_score=q_eval3['score'],
                image_quality_details_json=json.dumps(q_eval3['metrics']),
                ai_confidence=0.98,
                defect_detected=False,
                primary_defect="Intact Surface",
                ai_metadata_json=json.dumps(ai_res3['ai_metadata']),
                preliminary_risk_score=12,
                concern_level="LOW",
                recommendation="MONITOR",
                explanation_json=json.dumps(risk_res3['explanation']),
                questionnaire_json=json.dumps({'water_leakage': 'minor', 'vibrations': False}),
                temporal_status="NEW",
                created_at=datetime.now(timezone.utc) - timedelta(days=15)
            )
            db.session.add(insp3)
            db.session.commit()

        print("Realistic historical inspections and alerts seeded successfully.")

if __name__ == '__main__':
    seed_inspections()
