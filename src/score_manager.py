import json 
import os 
import sys 
from pathlib import Path 

class ScoreManager:
    def __init__(self, max_entries=5):
        self.max_entries = max_entries
        self.file_path = self.get_storage_path()
        self.scores = self.load_scores()

    def get_storage_path(self): 
        if getattr(sys, "frozen", False): 
            base_dir = Path(sys.executable).resolve().parent
        else:
            base_dir = Path(__file__).resolve().parent
        return base_dir / "ranking.json"
    
    def load_scores(self):
        if not self.file_path.exists():
            return []
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return sorted(data, key=lambda x: x.get("score", 0), reverse=True)[:self.max_entries]
        except (json.JSONDecodeError, OSError):
            return []

    def is_high_score(self, score): 
        if score <= 0:
            return False
        if len(self.scores) < self.max_entries: 
            return True 
        return score > self.scores[-1]["score"]


    def add_score(self, name, score, wave):
        clean_name = name.strip().upper() or "ANON"
        self.scores.append({
            "name": clean_name[:10],
            "score": int(score),
            "wave": int(wave)
        })
        self.scores = sorted(self.scores, key=lambda x: x["score"], reverse=True)[:self.max_entries]
        self.save_scores()
    def save_scores(self):
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.scores, f, indent=4, ensure_ascii=False)
        except OSError:
            pass
        