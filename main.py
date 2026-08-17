from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import numpy as np
import os

# Internal Imports
from core.model import TGQANNModel
from engines.zta_engine import ZTAEnforcementEngine
from utils.reporter import SecurityReporter

app = FastAPI(
    title='TG-QANN Security Service',
    description='Quantum-Augmented Neural Network for Zero Trust Enforcement'
)

# Global instances
model = TGQANNModel(n_qubits=8, n_layers=4)
engine = ZTAEnforcementEngine(model)

class InferRequest(BaseModel):
    entity_id: str
    features: list[float]

@app.on_event("startup")
async def startup_event():
    """Ensure the environment is ready for data persistence on startup."""
    if not os.path.exists('data'):
        os.makedirs('data')
        print("📁 Initialized storage directory: /data")

@app.get('/health')
async def health():
    """Health check for monitoring tools."""
    return {"status": "online", "engine": "TG-QANN-V1"}

@app.post('/infer')
async def infer(req: InferRequest):
    try:
        # 1. Validate Input Dimensions
        # (Assuming n_qubits=8, we expect 8 features for angle encoding)
        if len(req.features) < 8:
            raise HTTPException(status_code=400, detail="Feature vector must have at least 8 elements.")

        # 2. Convert and Evaluate
        feats = np.array(req.features, dtype=np.float64)
        result = engine.evaluate(req.entity_id, feats)
        
        # 3. Persistent Logging via Reporter
        # This creates the CSV that the dashboard needs
        SecurityReporter.save_log(result)
        
        return result

    except Exception as e:
        # Catch-all for quantum circuit simulation errors
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # host 0.0.0.0 allows external access; 127.0.0.1 is for local only
    uvicorn.run(app, host="0.0.0.0", port=8000)