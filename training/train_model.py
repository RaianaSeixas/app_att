import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

data_path = os.path.join("data", "Titanic-Dataset.csv")

df = pd.read_csv(data_path)

df = df.drop(columns=["PassengerId", "Name", "Ticket", "Cabin"], errors="ignore")

# Tratamento de valores ausentes
df = df.fillna({
    "Age": df["Age"].median(),
    "Embarked": df["Embarked"].mode()[0] if "Embarked" in df.columns else None,
    "Fare": df["Fare"].median()
})

# Variáveis categóricas
label_encoders = {}
for col in ["Sex", "Embarked"]:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    label_encoders[col] = le

# Divisão entre features e target
X = df.drop("Survived", axis=1)
y = df["Survived"]

# Divisão treino-teste
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Treinar modelo
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# Caminho de salvamento
current_dir = os.path.dirname(__file__)
models_dir = os.path.join(current_dir, "..", "models")
models_dir = os.path.abspath(models_dir)
os.makedirs(models_dir, exist_ok=True)

# Salva os arquivos
joblib.dump(model, os.path.join(models_dir, "model.pkl"))
joblib.dump(label_encoders, os.path.join(models_dir, "encoders.pkl"))
X_test.to_json(os.path.join(models_dir, "X_test.json"), orient="records", indent=4)
joblib.dump(y_test, os.path.join(models_dir, "y_test.pkl"))

print(f"💾 Modelo e dados de teste salvos em: {models_dir}")