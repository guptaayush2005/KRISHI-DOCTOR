"""Step 10: Safe, rollback-ready model registration & promotion guard.

NEVER overwrites v1.0 automatically — registers candidate into model_versions table
and only flips is_active=True when promotion_gate.passed is True and --promote is set.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-card", required=True)
    ap.add_argument("--version-tag", required=True)
    ap.add_argument("--artifact-name", required=True)
    ap.add_argument("--artifact-size-mb", type=float, default=0.0)
    ap.add_argument("--promote", action="store_true", help="Switch active production pointer if gate passes")
    ap.add_argument("--rollback-to", default="", help="Rollback active pointer to an existing version_tag")
    args = ap.parse_args()

    from app.database import SessionLocal, init_db
    from app.models import ModelClassMetric, ModelVersion

    init_db()
    db = SessionLocal()
    try:
        if args.rollback_to:
            target = db.query(ModelVersion).filter(ModelVersion.version_tag == args.rollback_to).first()
            if not target:
                raise SystemExit(f"ROLLBACK FAILED: version '{args.rollback_to}' not found.")
            db.query(ModelVersion).update({ModelVersion.is_active: False})
            target.is_active = True
            db.commit()
            print(f"ROLLED BACK ACTIVE MODEL -> {target.version_tag}")
            return

        card = json.loads(Path(args.model_card).read_text(encoding="utf-8"))
        gate = card.get("promotion_gate", {})
        if args.promote and not gate.get("passed"):
            raise SystemExit(f"PROMOTION BLOCKED BY GATE: {gate.get('reasons')}")
        if args.promote and not card.get("commercial_only", False):
            raise SystemExit("PROMOTION BLOCKED: Non-commercial/research-only model cannot be promoted to production.")

        existing = db.query(ModelVersion).filter(ModelVersion.version_tag == args.version_tag).first()
        if existing:
            raise SystemExit(f"Version tag '{args.version_tag}' already exists. Use a new unique version tag.")

        val = card["val"]
        field = card.get("field_test")
        crops_detected = sorted({ck.split("_")[0].lower() for ck in card.get("classes", [])})
        mv = ModelVersion(
            version_tag=args.version_tag,
            architecture=card["architecture"],
            artifact_name=args.artifact_name,
            artifact_size_mb=args.artifact_size_mb,
            num_crops=len(crops_detected),
            num_classes=card["num_classes"],
            val_accuracy=val["top1_accuracy_pct"],
            macro_precision=val.get("macro_precision_pct"),
            macro_recall=val.get("macro_recall_pct"),
            macro_f1=val["macro_f1_pct"],
            field_test_accuracy=field["top1_accuracy_pct"] if field else None,
            calibration_ece=val.get("ece"),
            is_active=False,
            is_staging=True,
            trained_at=card.get("evaluated_at"),
            limitations_md="Auto-registered from verified model_card.json. Verify real-field metrics before scaling.",
        )
        db.add(mv)
        db.flush()

        for row in val.get("per_class", []):
            db.add(ModelClassMetric(
                model_version_id=mv.id,
                class_key=row["class_key"],
                split="val",
                support=row["support"],
                precision_pct=row["precision_pct"],
                recall_pct=row["recall_pct"],
                f1_pct=row["f1_pct"],
            ))
        if field:
            for row in field.get("per_class", []):
                db.add(ModelClassMetric(
                    model_version_id=mv.id,
                    class_key=row["class_key"],
                    split="field_test",
                    support=row["support"],
                    precision_pct=row["precision_pct"],
                    recall_pct=row["recall_pct"],
                    f1_pct=row["f1_pct"],
                ))

        if args.promote:
            db.query(ModelVersion).update({ModelVersion.is_active: False})
            mv.is_active = True
            mv.is_staging = False

        db.commit()
        print(f"REGISTERED {mv.version_tag} | active={mv.is_active} | staging={mv.is_staging}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
