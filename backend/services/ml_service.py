import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    recall_score,
    roc_auc_score,
)
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

PYDATA_BASE = "https://raw.githubusercontent.com/wesm/pydata-book/3rd-edition/datasets"


def run_eda_datasets():
    # 1) Titanic EDA
    titanic = pd.read_csv(f"{PYDATA_BASE}/titanic/train.csv")
    titanic_eda = {
        "rows": int(titanic.shape[0]),
        "cols": int(titanic.shape[1]),
        "missing_values": titanic.isnull().sum().to_dict(),
        "survival_by_sex": titanic.groupby("Sex")["Survived"].mean().round(4).to_dict(),
        "survival_by_pclass": {
            f"{k}등석": round(float(v), 4)
            for k, v in titanic.groupby("Pclass")["Survived"].mean().items()
        },
        "age_stats": {
            "mean": round(float(titanic["Age"].mean()), 2),
            "median": round(float(titanic["Age"].median()), 2),
            "max": round(float(titanic["Age"].max()), 2),
        },
    }

    # 2) USA Baby Names (2010) EDA
    names = pd.read_csv(
        f"{PYDATA_BASE}/babynames/yob2010.txt", names=["name", "sex", "births"]
    )
    top_female = (
        names[names["sex"] == "F"]
        .nlargest(10, "births")[["name", "births"]]
        .to_dict(orient="records")
    )
    top_male = (
        names[names["sex"] == "M"]
        .nlargest(10, "births")[["name", "births"]]
        .to_dict(orient="records")
    )
    babynames_eda = {
        "total_names": int(len(names)),
        "total_births": int(names["births"].sum()),
        "births_by_sex": names.groupby("sex")["births"].sum().to_dict(),
        "top10_female": top_female,
        "top10_male": top_male,
    }

    return {"titanic": titanic_eda, "babynames": babynames_eda}


def run_titanic_benchmark():
    train_df = pd.read_csv(f"{PYDATA_BASE}/titanic/train.csv")
    test_df = pd.read_csv(f"{PYDATA_BASE}/titanic/test.csv")
    gt_df = pd.read_csv(f"{PYDATA_BASE}/titanic/genderclassmodel.csv")

    features = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"]
    X_train = train_df[features]
    y_train = train_df["Survived"]

    merged_test = test_df.merge(gt_df, on="PassengerId", how="inner")
    X_test = merged_test[features]
    y_test = merged_test["Survived"]

    num_cols = ["Age", "SibSp", "Parch", "Fare"]
    cat_cols = ["Pclass", "Sex", "Embarked"]

    preprocessor = ColumnTransformer(
        [
            (
                "num",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                num_cols,
            ),
            (
                "cat",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        (
                            "ohe",
                            OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                        ),
                    ]
                ),
                cat_cols,
            ),
        ]
    )

    models = {
        "KNN": KNeighborsClassifier(n_neighbors=7),
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Naive Bayes": GaussianNB(),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, random_state=42),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, max_depth=6, random_state=42
        ),
        "XGBoost": XGBClassifier(
            n_estimators=150,
            max_depth=4,
            learning_rate=0.05,
            eval_metric="logloss",
            random_state=42,
        ),
    }

    results = []
    for name, clf in models.items():
        pipe = Pipeline([("prep", preprocessor), ("clf", clf)])
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        y_prob = pipe.predict_proba(X_test)[:, 1]

        results.append(
            {
                "model": name,
                "recall": round(float(recall_score(y_test, y_pred)), 4),
                "f1_score": round(float(f1_score(y_test, y_pred)), 4),
                "auroc": round(float(roc_auc_score(y_test, y_prob)), 4),
                "prauc": round(float(average_precision_score(y_test, y_prob)), 4),
            }
        )

    results_sorted = sorted(
        results, key=lambda x: (x["f1_score"], x["prauc"]), reverse=True
    )
    return {
        "comparison": results_sorted,
        "best_model": results_sorted[0],
    }