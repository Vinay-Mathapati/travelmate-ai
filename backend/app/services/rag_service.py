from typing import Any, Dict, List
import faiss
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sqlalchemy.orm import Session

from app.models import Destination


EXTRA_KNOWLEDGE_DOCS = [
    {
        "destination": "Karnataka Overview",
        "topic": "Waterfalls near Bengaluru",
        "text": (
            "Top waterfalls accessible from Bengaluru: Shivanasamudra Falls (Gaganachukki & Bharachukki, ~135 km, 3 hours), "
            "Mekedatu & Chunchi Falls (~95 km, 2.5 hours), Hogenakkal Falls (~125 km), Abbey & Iruppu Falls in Coorg (~260 km), "
            "Hebbe & Manikyadhara Falls in Chikkamagaluru (~250 km), and Jog Falls in Shivamogga (~400 km, overnight train or drive)."
        ),
    },
    {
        "destination": "Karnataka Overview",
        "topic": "Family Trips in Karnataka",
        "text": (
            "Best family-friendly destinations in Karnataka: Mysuru (Mysore Palace, Zoo, Brindavan Gardens, Ranganathittu Bird Sanctuary), "
            "Coorg (Dubare Elephant Camp, gentle coffee estate stays, Raja's Seat), Udupi (Sri Krishna Matha, Malpe Beach, calm coastal food), "
            "and Chikkamagaluru (scenic plantations and viewpoints without strenuous trekking)."
        ),
    },
    {
        "destination": "Karnataka Overview",
        "topic": "Budget-Friendly Karnataka Travel Tips",
        "text": (
            "Budget travel tips in Karnataka: Use KSRTC Airavat / Rajahamsa buses or Indian Railways overnight trains from Bengaluru "
            "(₹300–₹900 per leg), stay in KSTDC Mayura properties, homestays, or hostels (₹1,000–₹1,800/night), eat at local darshinis, "
            "khanavalis, and temple prasada halls (₹250–₹500/day), and travel off-peak weekdays. A 3-day Chikkamagaluru or Hampi trip "
            "can comfortably fit under ₹6,500–₹8,000 per person using KSRTC buses, shared jeeps/scooters, and budget homestays."
        ),
    },
    {
        "destination": "Karnataka Overview",
        "topic": "Seasonal & Weather Travel Guide",
        "text": (
            "Best seasons across Karnataka: Post-monsoon and winter (October to February) is ideal across Hampi, Badami, Mysuru, Gokarna, "
            "Udupi, and Coorg. Peak monsoon (July to September) brings Jog Falls, Hebbe Falls, and Western Ghats treks to full glory, "
            "though heavy rain requires waterproof gear and caution on hill roads."
        ),
    },
]


class TourismRAGIndex:
    """FAISS-backed Retrieval-Augmented Generation index over verified tourism documents."""

    def __init__(self) -> None:
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer: TfidfVectorizer | None = None
        self.index: faiss.IndexFlatIP | None = None

    def build_from_db(self, db: Session) -> None:
        docs: List[Dict[str, Any]] = []
        destinations = db.query(Destination).all()

        for dest in destinations:
            attr_names = ", ".join(a.name for a in dest.attractions)
            rest_names = ", ".join(f"{r.name} ({r.specialty_dish})" for r in dest.restaurants)
            hotel_names = ", ".join(
                f"{h.name} (~₹{h.approx_price_per_night_inr}/night ref)" for h in dest.hotels
            )
            docs.append(
                {
                    "destination": dest.name,
                    "topic": "Overview & Planning",
                    "text": (
                        f"{dest.name} ({dest.location_label}, {dest.state}, {dest.country}). "
                        f"Categories: {', '.join(dest.tags)}. {dest.short_description} {dest.overview} "
                        f"Best time to visit: {dest.best_time_to_visit}. Ideal duration: {dest.ideal_days} days. "
                        f"Typical estimated budget: ₹{dest.estimated_budget_inr} per person. "
                        f"Top attractions: {attr_names}. Reference stays: {hotel_names}. Notable food: {rest_names}."
                    ),
                }
            )
            docs.append(
                {
                    "destination": dest.name,
                    "topic": "History & Heritage",
                    "text": f"History of {dest.name}: {dest.history}",
                }
            )
            for attr in dest.attractions:
                docs.append(
                    {
                        "destination": dest.name,
                        "topic": f"Attraction: {attr.name}",
                        "text": (
                            f"{attr.name} in {dest.name} ({attr.category}): {attr.description} "
                            f"Suggested visit duration: {attr.visit_duration_hours} hours. "
                            f"Entry fee: ₹{attr.entry_fee_inr}. Timings: {attr.timings}. "
                            f"Best time: {attr.best_time_of_day}. Tip: {attr.tips}"
                        ),
                    }
                )

        docs.extend(EXTRA_KNOWLEDGE_DOCS)
        self.documents = docs
        corpus = [f"{d['destination']} {d['topic']} {d['text']}" for d in docs]

        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=4096)
        matrix = self.vectorizer.fit_transform(corpus).astype(np.float32).toarray()
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        normalized = matrix / norms

        dim = normalized.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(normalized)

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        if not self.index or not self.vectorizer or not self.documents:
            return []
        q_vec = self.vectorizer.transform([query]).astype(np.float32).toarray()
        norm = np.linalg.norm(q_vec, axis=1, keepdims=True)
        if norm[0][0] > 0:
            q_vec = q_vec / norm
        scores, indices = self.index.search(q_vec, min(top_k, len(self.documents)))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            doc = self.documents[idx]
            results.append(
                {
                    "destination": doc["destination"],
                    "topic": doc["topic"],
                    "text": doc["text"],
                    "score": round(float(score), 4),
                }
            )
        return results


rag_index = TourismRAGIndex()
