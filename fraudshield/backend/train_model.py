# backend/train_model.py
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib

def make_synthetic(n=5000, seed=42):
    rng = np.random.RandomState(seed)
    searches = rng.poisson(3, n) + rng.binomial(1, 0.05, n) * 10
    days_last = rng.exponential(30, n)
    device_changes = rng.binomial(3, 0.2, n)
    ip_mismatch = rng.binomial(1, 0.08, n)
    avg_booking = np.round(np.abs(rng.normal(300, 200, n)), 2)
    chargeback = rng.binomial(1, 0.02, n)
    score = (searches > 8).astype(int) + ip_mismatch + chargeback + (device_changes > 2).astype(int)
    y = (score >= 2).astype(int)
    df = pd.DataFrame({
        "searches_per_hour": searches,
        "days_since_last_booking": days_last,
        "device_changes": device_changes,
        "ip_region_mismatch": ip_mismatch,
        "avg_booking_value": avg_booking,
        "chargeback_history": chargeback,
        "label": y
    })
    return df

if __name__ == "__main__":
    df = make_synthetic(8000)
    X = df.drop(columns=["label"])
    y = df["label"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    print("Train score:", clf.score(X_train, y_train))
    print("Test score:", clf.score(X_test, y_test))
    joblib.dump(clf, "model.pkl")
    print("Saved model to model.pkl")
