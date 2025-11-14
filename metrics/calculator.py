from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

def calculate_metrics(y_true, y_pred):
    """
    Calcula métricas de avaliação para predições de classificação.

    Parameters
    ----------
    y_true : array-like
        Valores reais (ground truth).
    y_pred : array-like
        Valores previstos pelo modelo.

    Returns
    -------
    dict
        Dicionário com accuracy, precision, recall e f1.
    """
    return {
        "accuracy": float(round(accuracy_score(y_true, y_pred), 4)),
        "precision": float(round(precision_score(y_true, y_pred, zero_division=0), 4)),
        "recall": float(round(recall_score(y_true, y_pred, zero_division=0), 4)),
        "f1": float(round(f1_score(y_true, y_pred, zero_division=0), 4)),
    }
