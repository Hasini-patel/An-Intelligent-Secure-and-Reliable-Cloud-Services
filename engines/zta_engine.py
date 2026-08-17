import time
import numpy as np
from core.model import TGQANNModel
from utils.reporter import SecurityReporter

class ZTAEnforcementEngine:
    def __init__(self, model: TGQANNModel):
        self.model = model

    def evaluate(self, entity_id: str, features: np.ndarray) -> dict:
        score = self.model.predict(features)
        decision = self._threshold(score)
        
        record = {
            'entity': entity_id,
            'score': round(score, 4),
            'decision': decision,
            'ts': time.time(),
        }
        
        # Auto-log to ensure the dashboard sees the data immediately
        SecurityReporter.save_log(record)
        return record

    def _threshold(self, score: float) -> str:
        if score > 0.85: return 'QUARANTINE'
        if score > 0.30: return 'STEP_UP_AUTH'
        return 'ALLOW'