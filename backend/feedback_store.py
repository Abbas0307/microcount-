#!/usr/bin/env python3
"""
MicroCount AI - Human-in-the-Loop Feedback & Active Learning Store
Manages verification queues, human corrections, and active learning exports.
"""

import json
import time
from pathlib import Path
from typing import Dict, Any, List

BASE_DIR = Path(__file__).resolve().parent.parent
FEEDBACK_DIR = BASE_DIR / "data" / "feedback_queue"
REVIEWS_FILE = FEEDBACK_DIR / "reviews.jsonl"

class FeedbackStore:
    """Stores expert human biologist reviews for continuous model fine-tuning."""

    @classmethod
    def save_review(cls, review_data: Dict[str, Any]) -> Dict[str, Any]:
        FEEDBACK_DIR.mkdir(parents=True, exist_ok=True)
        review_record = {
            "review_id": f"rev_{int(time.time() * 1000)}",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "analysis_id": review_data.get("analysis_id", "manual"),
            "image_filename": review_data.get("image_filename", "unknown.png"),
            "particle_id": review_data.get("particle_id"),
            "action": review_data.get("action", "confirmed"), # confirmed, rejected, reclassified, adjusted
            "original_class": review_data.get("original_class"),
            "verified_class": review_data.get("verified_class"),
            "original_bbox": review_data.get("original_bbox"),
            "verified_bbox": review_data.get("verified_bbox"),
            "reviewer_notes": review_data.get("notes", "")
        }

        with open(REVIEWS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(review_record) + "\n")

        return review_record

    @classmethod
    def list_reviews(cls, limit: int = 50) -> List[Dict[str, Any]]:
        if not REVIEWS_FILE.exists():
            return []

        reviews = []
        with open(REVIEWS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        reviews.append(json.loads(line.strip()))
                    except Exception:
                        pass

        # Return latest reviews first
        return list(reversed(reviews))[:limit]

    @classmethod
    def get_queue_statistics(cls) -> Dict[str, Any]:
        reviews = cls.list_reviews(limit=10000)
        action_counts = {"confirmed": 0, "rejected": 0, "reclassified": 0, "adjusted": 0}
        for r in reviews:
            act = r.get("action", "confirmed")
            if act in action_counts:
                action_counts[act] += 1

        return {
            "total_reviews": len(reviews),
            "breakdown": action_counts,
            "ready_for_fine_tuning": len(reviews) >= 20
        }
