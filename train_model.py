import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


DATASET_PATH = "data/expanded_campus_energy_dataset.csv"
MODEL_DIR = "model"
MODEL_PATH = os.path.join(MODEL_DIR, "energy_model.pkl")
INFO_PATH = os.path.join(MODEL_DIR, "model_info.pkl")


def load_dataset():
    df = pd.read_csv(DATASET_PATH)

    df.columns = df.columns.str.strip()

    required_columns = [
        "Month",
        "Department",
        "Occupancy",
        "Working_Days",
        "Previous_Month_Consumption",
        "Energy_Consumption_kWh",
    ]

    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing columns in dataset: {missing_columns}")

    df = df.dropna(subset=required_columns)

    numeric_columns = [
        "Occupancy",
        "Working_Days",
        "Previous_Month_Consumption",
        "Energy_Consumption_kWh",
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna()

    return df


def train_model():
    print("Loading expanded dataset...")
    df = load_dataset()

    features = [
        "Month",
        "Department",
        "Occupancy",
        "Working_Days",
        "Previous_Month_Consumption",
    ]

    target = "Energy_Consumption_kWh"

    X = df[features]
    y = df[target]

    categorical_features = ["Month", "Department"]
    numeric_features = [
        "Occupancy",
        "Working_Days",
        "Previous_Month_Consumption",
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
            ("num", "passthrough", numeric_features),
        ]
    )

    # Tuned Random Forest model to reduce overfitting
    model = RandomForestRegressor(
        n_estimators=250,
        random_state=42,
        max_depth=8,
        min_samples_split=8,
        min_samples_leaf=4,
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
    )

    print("Training Random Forest model on expanded dataset...")
    pipeline.fit(X_train, y_train)

    train_predictions = pipeline.predict(X_train)
    test_predictions = pipeline.predict(X_test)

    train_r2 = r2_score(y_train, train_predictions)
    test_r2 = r2_score(y_test, test_predictions)

    mae = mean_absolute_error(y_test, test_predictions)
    mse = mean_squared_error(y_test, test_predictions)
    rmse = mse ** 0.5

    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(pipeline, MODEL_PATH)

    model_info = {
        "dataset_used": DATASET_PATH,
        "rows_used": len(df),
        "features": features,
        "target": target,
        "mae": mae,
        "mse": mse,
        "rmse": rmse,
        "train_r2_score": train_r2,
        "test_r2_score": test_r2,
    }

    joblib.dump(model_info, INFO_PATH)

    print("\nModel training completed successfully!")
    print("--------------------------------------")
    print(f"Dataset used: {DATASET_PATH}")
    print(f"Rows used: {len(df)}")
    print(f"Model saved at: {MODEL_PATH}")
    print(f"Train R2 Score: {train_r2:.4f}")
    print(f"Test R2 Score: {test_r2:.4f}")
    print(f"MAE: {mae:.2f}")
    print(f"RMSE: {rmse:.2f}")

    gap = train_r2 - test_r2

    if gap > 0.20:
        print("\nNote: Model may be overfitting slightly.")
    elif test_r2 < 0.50:
        print("\nNote: Model may be underfitting.")
    else:
        print("\nModel performance looks acceptable for prototype usage.")


if __name__ == "__main__":
    train_model()