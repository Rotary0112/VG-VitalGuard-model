import os
import pickle
import numpy as np
from sklearn.linear_model import LinearRegression

# 1️⃣ 確保 models 目錄存在
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

# 2️⃣ 生成假設的訓練數據
X_train = np.random.rand(100, 5)  # 100 筆 5 維特徵數據
y_train = np.random.rand(100)     # 100 個標籤

# 3️⃣ 訓練一個簡單的線性回歸模型
model = LinearRegression()
model.fit(X_train, y_train)

# 4️⃣ 儲存模型到 models/ 目錄內
MODEL_PATH = os.path.join(MODEL_DIR, "modelVer.6.01.pkl")

with open(MODEL_PATH, "wb") as f:
    pickle.dump(model, f)

print(f"✅ 新的模型已存儲到 {MODEL_PATH}")
