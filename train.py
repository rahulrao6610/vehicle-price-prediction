"""Rebuild the tuned Extra Trees pipeline from the original local CSV."""
from pathlib import Path
import sys
import joblib
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score, mean_absolute_percentage_error, root_mean_squared_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, RobustScaler
from features import engineer

def train(path):
    df = pd.read_csv(path)
    for col in df.select_dtypes(exclude="number"):
        df[col] = df[col].str.lower().str.strip()
    df["brand"] = df.name.str.split().str[0].replace({
        "maxda":"mazda","porcshce":"porsche","toyouta":"toyota","vw":"volkswagen",
        "vokswagen":"volkswagen","alfa-romero":"alfa-romeo"})
    groups = df.brand + " " + df.name.str.split().str[1:].str.join(" ")
    for col in ["doornumbers","cylindernumber"]:
        df[col] = df[col].map(dict(two=2,three=3,four=4,five=5,six=6,eight=8,twelve=12))
    raw = df.drop(columns=["ID","name","price"])
    X, y = engineer(raw), df.price
    train_id, test_id = next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(X,y,groups))
    assert set(groups.iloc[train_id]).isdisjoint(groups.iloc[test_id])
    num = X.select_dtypes(include="number").columns.tolist()
    cat = X.select_dtypes(exclude="number").columns.tolist()
    prep = ColumnTransformer([
        ("num",Pipeline([("imputer",SimpleImputer(strategy="median")),("scaler",RobustScaler())]),num),
        ("cat",Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),
                         ("encoder",OneHotEncoder(drop="first",handle_unknown="ignore",sparse_output=False))]),cat)])
    trees = ExtraTreesRegressor(n_estimators=200,max_depth=20,max_features=.9,random_state=42)
    reg = TransformedTargetRegressor(regressor=trees,func=np.log1p,inverse_func=np.expm1)
    model = Pipeline([("preprocessor",prep),("model",reg)])
    model.fit(X.iloc[train_id],y.iloc[train_id])
    pred = model.predict(X.iloc[test_id])
    actual = y.iloc[test_id]
    metrics = dict(R2=r2_score(actual,pred),MAE=mean_absolute_error(actual,pred),
        RMSE=root_mean_squared_error(actual,pred),MAPE=100*mean_absolute_percentage_error(actual,pred),
        training=len(train_id),testing=len(test_id))
    print(metrics)
    sample = raw.iloc[train_id]
    fields = {}
    for col in raw:
        s = sample[col]
        if col in cat or col in ['symboling','doornumbers','cylindernumber']:
            fields[col] = sorted(s.unique().tolist())
        else:
            fields[col] = (float(s.min()),float(s.max()))
    bundle = dict(model=model,metrics=metrics,fields=fields,example=sample.iloc[0].to_dict())
    joblib.dump(bundle,'vehicle.joblib',compress=3)
    restored = joblib.load('vehicle.joblib')
    np.testing.assert_allclose(pred,restored['model'].predict(engineer(raw.iloc[test_id])))
    print('Reload verified')
if __name__ == '__main__':
    train(Path(sys.argv[1]))
