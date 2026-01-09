import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score

def train_model(data_path="data/processed_data.csv", model_path="data/model.pkl"):
    print("Loading data...")
    df = pd.read_csv(data_path)
    
    # Features & Target
    X = df[['Area_Clean', 'BHK_Clean', 'Location']]
    y = df['Price_Clean']
    
    # Preprocessing Pipeline
    # Numeric features (Area, BHK) pass through
    # Categorical (Location) gets OneHotEncoded
    
    categorical_features = ['Location']
    numeric_features = ['Area_Clean', 'BHK_Clean']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', 'passthrough', numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
        ])
    
    # Model Pipeline
    model = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    
    # Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training model...")
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Model Trained. MAE: {mae:,.2f}, R2: {r2:.2f}")
    
    # Save
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_model()
