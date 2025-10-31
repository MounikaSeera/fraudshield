# backend/utils.py
import numpy as np

def compute_fraud_score(prob):
    return int(np.round(prob * 100))

def decision_from_score(score, thresholds=(40, 70)):
    if score <= thresholds[0]:
        return "ALLOW"
    elif score <= thresholds[1]:
        return "LIMIT"
    else:
        return "BLOCK"
