import pandas as pd
import numpy as np
import os
import time
from datetime import datetime, timedelta

def generate_audit_log(filename="data/audit_log.csv", num_records=50):
    """Generates a realistic audit log for the TG-QANN dashboard."""
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    entities = [
        "USR_ALPHA_92", "IOT_SENSOR_04", "DB_ADMIN_ROOT", 
        "GUEST_WIFI_EXT", "API_GATEWAY_PROD", "SEC_CAM_LOBBY"
    ]
    
    data = []
    current_time = datetime.now()

    print(f"Creating {num_records} mock security events...")

    for i in range(num_records):
        # 1. Select a random entity
        entity = np.random.choice(entities)
        
        # 2. Generate a score with a realistic distribution
        # Most traffic is low-risk (0.0 - 0.3), some suspicious (0.3 - 0.7), few critical (> 0.8)
        rand_val = np.random.random()
        if rand_val < 0.7:
            score = np.random.uniform(0.01, 0.29)
        elif rand_val < 0.9:
            score = np.random.uniform(0.31, 0.75)
        else:
            score = np.random.uniform(0.86, 0.99)
            
        # 3. Assign decision based on TG-QANN thresholds
        if score > 0.85:
            decision = "QUARANTINE"
        elif score > 0.30:
            decision = "STEP_UP_AUTH"
        else:
            decision = "ALLOW"
            
        # 4. Generate timestamp (staggered backwards in time)
        ts_date = current_time - timedelta(minutes=i * np.random.randint(5, 15))
        
        data.append({
            "entity": entity,
            "score": round(score, 4),
            "decision": decision,
            "ts": ts_date.strftime('%Y-%m-%d %H:%M:%S')
        })

    # Create DataFrame and save
    df = pd.DataFrame(data)
    
    # Sort by time ascending for the dashboard
    df = df.sort_values(by="ts")
    
    df.to_csv(filename, index=False)
    print(f"✅ Success: {filename} has been populated with {num_records} records.")

if __name__ == "__main__":
    generate_audit_log()