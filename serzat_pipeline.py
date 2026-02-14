# serzat_pipeline.py

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import lightgbm as lgb
import xgboost as xgb
import joblib
import requests
import json
import schedule
import time
from datetime import datetime, timedelta

# veri toplama ve etl

def load_data(file_path):
    df = pd.read_csv(file_path)
    return df

def preprocess_data(df):
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    df.fillna(method='ffill', inplace=True)
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    return df

# model oluşturma ksım 

def train_model(df, target_col, model_type='lightgbm'):
    X = df.drop(columns=[target_col])
    y = df[target_col]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    if model_type == 'lightgbm':
        model = lgb.LGBMRegressor(n_estimators=500, learning_rate=0.05, max_depth=7, random_state=42)
    elif model_type == 'xgboost':
        model = xgb.XGBRegressor(n_estimators=500, learning_rate=0.05, max_depth=7, random_state=42)
    else:
        raise ValueError("model_type must be 'lightgbm' or 'xgboost'")
    
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print(f"[{datetime.now()}] RMSE: {np.sqrt(mean_squared_error(y_test, y_pred)):.4f}")
    print(f"[{datetime.now()}] R2: {r2_score(y_test, y_pred):.4f}")

    df['predicted_' + target_col] = model.predict(df.drop(columns=[target_col]))
    return model, df

# oluştuurla  modeli kaydetme 

def save_model(model, filename):
    joblib.dump(model, filename)
    print(f"[{datetime.now()}] Model '{filename}' olarak kaydedildi.")

# burası basically önemli POWER BI entegrasyonu  kısmı 
def get_access_token(client_id, client_secret, tenant_id):
    url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
    data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "scope": "https://analysis.windows.net/powerbi/api/.default"
    }
    response = requests.post(url, data=data)
    response.raise_for_status()
    token = response.json().get("access_token")
    return token

def push_to_powerbi(df, dataset_id, table_name, access_token):
    url = f"https://api.powerbi.com/v1.0/myorg/datasets/{dataset_id}/tables/{table_name}/rows"
    data = df.to_dict(orient='records')
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}"
    }
    payload = json.dumps({"rows": data})
    response = requests.post(url, headers=headers, data=payload)
    if response.status_code == 200:
        print(f"[{datetime.now()}] Veri Power BI'a başarıyla gönderildi!")
    else:
        print(f"[{datetime.now()}] Hata: {response.status_code} - {response.text}")

# oluşturduğumm pipeline ana akış chapterı

def run_pipeline():
    try:
        print(f"[{datetime.now()}] Pipeline başlatıldı.")

        # data işleme
        data = load_data("servis_verisi.csv")
        data = preprocess_data(data)

        # modeli eğitiyoruz
        model, data_with_pred = train_model(data, target_col='fuel_consumption', model_type='lightgbm')

        # eğitilen modeli kaydetme 
        save_model(model, "serzat_model.pkl")

        # token yenileme
        CLIENT_ID = "YOUR_CLIENT_ID"
        CLIENT_SECRET = "YOUR_CLIENT_SECRET"
        TENANT_ID = "YOUR_TENANT_ID"
        DATASET_ID = "xxxx-xxxx-xxxx-xxxx"
        TABLE_NAME = "ServisTahmin"

        token = get_access_token(CLIENT_ID, CLIENT_SECRET, TENANT_ID)

        # power BI a data gönderme 
        push_to_powerbi(data_with_pred, DATASET_ID, TABLE_NAME, token)

        print(f"[{datetime.now()}] Pipeline tamamlandı.")

    except Exception as e:
        print(f"[{datetime.now()}] Hata oluştu: {e}")

# zamanlamalı çalışma hani pipeline şu dilimde çaıştırdın 
'''

schedule.every().day.at("02:00").do(run_pipeline)

print(f"[{datetime.now()}] Zamanlanmış pipeline başlatıldı.")

while True:
    schedule.run_pending()
    time.sleep(60)

'''