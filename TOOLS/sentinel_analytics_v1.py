"""
UMBRA TOOL: SENTINEL_ANALYTICS_V1
Generated: 2026-04-11T10:39:26.096308
Source: Autonomous Evolution
"""
import sys, os
sys.path.append(r'C:\UMBRA_CORE')

import json
import statistics
from datetime import datetime

def SENTINEL_ANALYTICS_V1(data_input):
    """
    Melakukan analisis anomali statistik pada aliran data numerik.
    Mendeteksi lonjakan di luar ambang batas Standar Deviasi.
    """
    try:
        if not data_input or not isinstance(data_input, list):
            return {"status": "error", "message": "Invalid input format"}

        values = [item['value'] for item in data_input if 'value' in item]
        
        if len(values) < 2:
            return {"status": "insufficient_data", "timestamp": str(datetime.now())}

        mean_val = statistics.mean(values)
        stdev_val = statistics.stdev(values)
        threshold = mean_val + (2 * stdev_val)

        anomalies = [
            {"index": i, "value": v, "z_score": (v - mean_val) / stdev_val if stdev_val > 0 else 0}
            for i, v in enumerate(values) if v > threshold
        ]

        result = {
            "sentinel_id": "ANALYTICS_V1_ACTIVE",
            "timestamp": datetime.utcnow().isoformat(),
            "metrics": {
                "count": len(values),
                "mean": round(mean_val, 4),
                "stdev": round(stdev_val, 4),
                "threshold_limit": round(threshold, 4)
            },
            "analysis": {
                "anomaly_detected": len(anomalies) > 0,
                "anomaly_count": len(anomalies),
                "details": anomalies
            }
        }
        return result

    except Exception as e:
        return {"status": "critical_failure", "error": str(e)}

if __name__ == "__main__":
    # Mock data for immediate execution
    sample_stream = [
        {"value": 10}, {"value": 12}, {"value": 11}, {"value": 13},
        {"value": 12}, {"value": 95}, {"value": 11}, {"value": 12}
    ]
    
    execution_output = SENTINEL_ANALYTICS_V1(sample_stream)
    print(json.dumps(execution_output, indent=4))