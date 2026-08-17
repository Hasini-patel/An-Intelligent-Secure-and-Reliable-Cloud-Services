import pandas as pd
import os
from datetime import datetime

class SecurityReporter:
    @staticmethod
    def save_log(record: dict, filename="data/audit_log.csv"):
        # RECTIFICATION: Ensure the directory exists
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        df = pd.DataFrame([record])
        df['ts'] = datetime.fromtimestamp(record['ts']).strftime('%Y-%m-%d %H:%M:%S')
        
        # Append to CSV
        df.to_csv(filename, mode='a', header=not os.path.exists(filename), index=False)

    @staticmethod
    def get_summary(filename="data/audit_log.csv"):
        if not os.path.exists(filename):
            return {"ALLOW": 0, "QUARANTINE": 0, "STEP_UP_AUTH": 0}
        df = pd.read_csv(filename)
        return df['decision'].value_counts().to_dict()