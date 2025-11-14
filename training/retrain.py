import os
import pandas as pd
import joblib
import uuid
from datetime import datetime
from database.connection import get_connection
from database.model_repo import register_model, switch_active_model
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
# from utils.versioning import get_next_model_version
from config.config import settings


def _save_retraining_record(model_name, model_version, model_type, model_id):
    """Salva no histórico de retrainings."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO retrainings (call_id, model_id, model_name, model_version, model_type, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            str(uuid.uuid4()),
            model_id,
            model_name,
            model_version,
            model_type,
            "completed",
            datetime.utcnow().isoformat(),
        ),
    )
    conn.commit()
    conn.close()

def retrain_and_save(model_name: str, model_version: str, model_type: str):
# def retrain_and_save(model_name: str, model_type: str):
    """
    Retreina um novo modelo baseado no dataset Titanic.
    Atualiza banco com nova versão e registra status.
    """
    data_path = os.path.join("data", "Titanic-Dataset.csv")
    df = pd.read_csv(data_path)

    df = df.drop(columns=["PassengerId", "Name", "Ticket", "Cabin"], errors="ignore")
    df = df.fillna({
        "Age": df["Age"].median(),
        "Fare": df["Fare"].median(),
        "Embarked": df["Embarked"].mode()[0],
    })

    # Codificação de variáveis categóricas
    label_encoders = {}
    for col in ["Sex", "Embarked"]:
        if col in df.columns:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            label_encoders[col] = le

    X = df.drop("Survived", axis=1)
    y = df["Survived"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(random_state=42)
    model.fit(X_train, y_train)

    # Definir nova versão e salvar modelo
    # model_version = get_next_model_version()
    models_dir = os.path.abspath(settings.model_dir)
    os.makedirs(models_dir, exist_ok=True)

    model_path = os.path.join(models_dir, f"model_{model_version}.pkl")
    joblib.dump(model, model_path)
    joblib.dump(label_encoders, os.path.join(models_dir, "encoders.pkl"))
    X_test.to_json(os.path.join(models_dir, "X_test.json"), orient="records", indent=4)
    joblib.dump(y_test, os.path.join(models_dir, "y_test.pkl"))

    # Registra o modelo no banco (gera model_id automaticamente)
    new_id = register_model(
        model_name=model_name,
        model_version=model_version,
        model_path=model_path,
        model_type=model_type
    )

    # Define como ativo
    switch_active_model(new_id)

    # Salva no histórico de retreinamentos
    _save_retraining_record(model_name, model_version, model_type, new_id)
        
        
    return {
        "model_id": new_id,
        "model_name": model_name,
        "model_version": model_version,
        "model_type": model_type,
        "model_path": model_path,
    }