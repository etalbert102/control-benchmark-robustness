"""Small fixed-complexity explanatory models with train-only preprocessing."""

import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler


def fit_predict(train, test, columns, C=1, alpha=10):
    scaler = StandardScaler().fit(train[columns].to_numpy(float))
    X, Z = scaler.transform(train[columns].to_numpy(float)), scaler.transform(test[columns].to_numpy(float))
    classes = np.unique(train.label)
    prob = np.zeros((len(test), 3))
    coefficients = []
    if len(classes) == 1:
        prob[:, int(classes[0])] = 1
    else:
        classifier = LogisticRegression(C=C, max_iter=3000, solver="lbfgs")
        with warnings.catch_warnings():
            warnings.simplefilter("error", ConvergenceWarning)
            classifier.fit(X, train.label, sample_weight=train.fit_weight)
        prob[:, classifier.classes_.astype(int)] = classifier.predict_proba(Z)
        for j, values in enumerate(classifier.coef_):
            label = classifier.classes_[-1] if len(classes) == 2 else classifier.classes_[j]
            coefficients.extend(
                dict(component="logit", target=int(label), feature=col, coefficient=float(v))
                for col, v in zip(columns, values)
            )
    regression = Ridge(alpha=alpha).fit(X, train[["lower", "upper"]], sample_weight=train.fit_weight)
    prediction = regression.predict(Z)
    for target, values in zip(["lower", "upper"], regression.coef_):
        coefficients.extend(
            dict(component="ridge", target=target, feature=col, coefficient=float(v))
            for col, v in zip(columns, values)
        )
    return prob, prediction, coefficients, scaler.mean_, scaler.scale_


def prediction_metrics(frame):
    p = frame[["p_preserved", "p_reversed", "p_unresolved"]].to_numpy()
    y = frame.label.to_numpy(int)
    actual = np.eye(3)[y]
    result = dict(
        rows=len(frame),
        log_loss=float(-np.log(np.clip(p[np.arange(len(y)), y], 1e-12, 1)).mean()),
        brier=float(np.mean(np.sum((p - actual) ** 2, axis=1))),
        accuracy=float(np.mean(p.argmax(axis=1) == y)),
        crossed_predicted_bounds=int(np.sum(frame.pred_lower > frame.pred_upper)),
    )
    for target in ["lower", "upper"]:
        truth, estimate = frame[target].to_numpy(), frame[f"pred_{target}"].to_numpy()
        mse = np.mean((truth - estimate) ** 2)
        variance = np.mean((truth - truth.mean()) ** 2)
        result[f"{target}_mae"] = float(np.mean(np.abs(truth - estimate)))
        result[f"{target}_r2"] = float(1 - mse / variance) if variance > 1e-20 else np.nan
    return result
