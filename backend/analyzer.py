import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from xgboost import XGBRegressor
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, LabelEncoder

class ModelAnalyzer:
    def __init__(self, df, domain):
        self.df = df
        self.domain = domain
        self.results = {}

    def run_analysis(self):
        # 1. Automated EDA
        eda_summary = self._get_eda_summary()
        self.results['eda'] = eda_summary
        
        # 2. Preprocessing
        X, y = self._preprocess_data()
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # 3. Enhanced Modeling Suite
        models = [
            ("Linear Regression", LinearRegression()),
            ("Ridge Regression", Ridge()),
            ("Lasso Regression", Lasso()),
            ("ElasticNet", ElasticNet()),
            ("Decision Tree", DecisionTreeRegressor()),
            ("Random Forest", RandomForestRegressor(n_estimators=100)),
            ("Gradient Boosting", GradientBoostingRegressor()),
            ("XGBoost", XGBRegressor()),
            ("SVM Regressor", SVR(kernel='rbf')),
            ("KNN Regressor", KNeighborsRegressor())
        ]
        
        model_results = []
        for name, model in models:
            try:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                
                mae = mean_absolute_error(y_test, y_pred)
                r2 = r2_score(y_test, y_pred)
                mard = self._calculate_mard(y_test, y_pred)
                
                model_results.append({
                    "model_name": name,
                    "MAE": round(float(mae), 4),
                    "R2": round(float(r2), 4),
                    "MARD": round(float(mard), 4)
                })
            except:
                continue

        self.results['models'] = model_results
        
        # 4. Inferred Selection: Sort by R2 descending
        sorted_results = sorted(model_results, key=lambda x: x['R2'], reverse=True)
        self.results['best_fit_model'] = sorted_results[0]
        self.results['runner_ups'] = sorted_results[1:5] # Top 4 runner-ups
        
        return self.results



    def _get_eda_summary(self):
        summary = {
            "columns": self.df.columns.tolist(),
            "n_rows": int(len(self.df)),
            "n_cols": int(len(self.df.columns)),
            "missing_values": self.df.isnull().sum().to_dict(),
            "data_types": self.df.dtypes.apply(lambda x: str(x)).to_dict(),
            "summary_stats": self.df.describe().to_dict()
        }
        return summary

    def _preprocess_data(self):
        # Automated preprocessing
        df = self.df.copy()
        
        # Impute missing values
        num_cols = df.select_dtypes(include=[np.number]).columns
        cat_cols = df.select_dtypes(exclude=[np.number]).columns
        
        num_imputer = SimpleImputer(strategy='mean')
        if len(num_cols) > 0:
            df[num_cols] = num_imputer.fit_transform(df[num_cols])
            
        cat_imputer = SimpleImputer(strategy='most_frequent')
        if len(cat_cols) > 0:
            df[cat_cols] = cat_imputer.fit_transform(df[cat_cols])
            
        # Label Encoding
        for col in cat_cols:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            
        # Target Selection (Simple: assume last column is target)
        target_col = df.columns[-1]
        y = df[target_col]
        X = df.drop(target_col, axis=1)
        
        # Scaling
        scaler = StandardScaler()
        X = scaler.fit_transform(X)
        
        return X, y

    def _calculate_mard(self, y_true, y_pred):
        # Mean Absolute Relative Difference (MARD)
        # Avoid division by zero
        mask = y_true != 0
        return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask]))
