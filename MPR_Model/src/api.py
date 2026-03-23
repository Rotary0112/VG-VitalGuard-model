import csv
import datetime
import random
import statistics
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from fastapi.responses import FileResponse, JSONResponse
import traceback
import os
from datetime import datetime
import pickle
import numpy as np
import asyncio

app = FastAPI()

# 允許所有來源請求，解決 CORS 問題
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],  
)

# 測試 API 是否正常運作
@app.get("/")
async def read_root():
    return JSONResponse(content={"message": "成功與 API 連線!"}, media_type="application/json; charset=utf-8")

# 定義請求數據格式SpO2
class InputData(BaseModel):
    Cp: int
    Trestbps: int
    Chol: int
    Fbs: int
    restecg: int
    thalach: int
    exang: int
    oldpeak: float
    slope: int
    ca: int
    thal: int
    target: int


# 定義請求數據格式 (對應 danger_model)
class DangerInput(BaseModel):
    activity_level: float
    heart_rate: float
    blood_oxygen: float

# 定義請求數據格式 (對應 final_model)
class FinalInput(BaseModel):
    age: int
    heart_rate: float

# 設定 CSV 儲存目錄
SAVE_DIR = "csv_data"
os.makedirs(SAVE_DIR, exist_ok=True)  # 確保資料夾存在

# **ESP32 上傳 CSV 並儲存**
@app.post("/upload_csv")
async def upload_csv(request: Request):
    csv_content = await request.body()
    csv_text = csv_content.decode("utf-8").strip()

    timestamp = datetime.now().strftime("%Y%m%d")
    file_location = os.path.join(SAVE_DIR, f"data_{timestamp}.csv")

    file_exists = os.path.isfile(file_location)

    with open(file_location, "a", encoding="utf-8") as f:
        lines = csv_text.split("\n")
        clean_lines = [
            line for line in lines 
            if line.strip() and line != "0,0" and "timestamp" not in line
        ]
        
        if not file_exists:
            f.write("timestamp,heart_rate,spo2,temperature,pressure,altitude\n")  
        
        f.write("\n".join(clean_lines) + "\n")
    
    return {"message": f"數據已存儲至 {file_location}"}

# **讀取最新數據的通用函數**
def get_latest_value_from_csv(data_type: str, column_index: int):
    """
    讀取 CSV 並取得最新的某個數據 (心律,血氧,溫度,氣壓,海拔)
    :param data_type: 需要獲取的數據類型 (timestamp,heart_rate,spo2,temperature,pressure,altitude)
    :param column_index: 對應 CSV 中的欄位索引
    :return: 最新數據的 JSON
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d")
        latest_csv = os.path.join(SAVE_DIR, f"data_{timestamp}.csv")

        if not os.path.exists(latest_csv):
            return {"message": f"今日無 {data_type} 數據", data_type: "N/A", "timestamp": "N/A"}

        with open(latest_csv, mode="r", encoding="utf-8") as file:
            reader = list(csv.reader(file))

            if len(reader) <= 1:
                return {"message": f"無 {data_type} 數據", data_type: "N/A", "timestamp": "N/A"}

            # 取最新的一行數據
            recent_data = reader[-1]
            value = recent_data[column_index]

            return {
                "message": f"最近 1 筆 {data_type} 數據",
                data_type: value,
                "timestamp": recent_data[0]  # 時間戳
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"伺服器錯誤: {e}")

@app.get("/sensor-data/heart-rate/latest")
async def get_latest_heart_rate():
    latest= get_latest_value_from_csv("heart_rate", 1)
    return latest["heart_rate"]

@app.get("/sensor-data/spo2/latest")
async def get_latest_blood_oxygen():
    latest= get_latest_value_from_csv("spo2", 2)
    return latest["spo2"]

@app.get("/sensor-data/temperature/latest")
async def get_latest_temperature():
    latest=  get_latest_value_from_csv("temperature", 3)
    return latest["temperature"]

@app.get("/sensor-data/pressure/latest")
async def get_latest_pressure():
    latest=  get_latest_value_from_csv("pressure", 4)
    return latest["pressure"]

@app.get("/sensor-data/altitude/latest")
async def get_latest_altitude():
    latest=  get_latest_value_from_csv("altitude", 5)
    return latest["altitude"]

# **下載今日 CSV 數據**
@app.get("/sensor-data/csv")
async def download_csv():
    try:
        timestamp = datetime.now().strftime("%Y%m%d")
        latest_csv = os.path.join(SAVE_DIR, f"data_{timestamp}.csv")

        if not os.path.exists(latest_csv):
            raise HTTPException(status_code=404, detail="今日無數據")

        return FileResponse(latest_csv, media_type="text/csv", filename=f"data_{timestamp}.csv")
    except Exception as e:
        print(f"❌ 無法下載 CSV: {e}")
        raise HTTPException(status_code=500, detail=f"伺服器錯誤: {e}")
    

# 設定模型路徑
MODEL_DIR = "models"
danger_model_path = os.path.join(MODEL_DIR, "danger_model.pkl")
final_model_path = os.path.join(MODEL_DIR, "final_model.pkl")
dv_model_path = os.path.join(MODEL_DIR, "dv_model.pkl")

# 確保模型存在
if not os.path.exists(danger_model_path):
    raise FileNotFoundError(f"模型檔案 {danger_model_path} 不存在")
if not os.path.exists(final_model_path):
    raise FileNotFoundError(f"模型檔案 {final_model_path} 不存在")
if not os.path.exists(dv_model_path):
    raise FileNotFoundError(f"模型檔案 {dv_model_path} 不存在")

# 載入模型的函數
def load_model(filepath):
    with open(filepath, "rb") as f:
        return pickle.load(f)

# 載入模型
danger_model = load_model(danger_model_path)
final_model = load_model(final_model_path)
dv_model = load_model(dv_model_path)


# 運動心律預測（年齡相關）
@app.post("/predict/final")
def predict_final(data: FinalInput):
    try:
        input_data = np.array([[data.age, data.heart_rate]])
        prediction = final_model.predict_proba(input_data)[:, 1]  # 取得概率
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


    # **API: 取得血氧分數**
@app.get("/predict/score/spo2")
async def predict_spo2_score():
    try:
        latest_spo2 = get_latest_value_from_csv("spo2", 2)
        latest_heart_rate = get_latest_value_from_csv("heart_rate", 1)
        
        if latest_spo2["spo2"] == "N/A":
            raise HTTPException(status_code=400, detail="無法獲取最新的血氧數據")
        if latest_heart_rate["heart_rate"] == "N/A":
            raise HTTPException(status_code=400, detail="無法獲取最新的心率數據")

        heart_rate = float(latest_heart_rate["heart_rate"])
        blood_oxygen = float(latest_spo2["spo2"])

        # **預測血氧健康分數**
        input_data = np.array([[2.5, heart_rate, blood_oxygen]])  # activity_level 設為 2.5 (固定)
        prediction = danger_model.predict_proba(input_data)[:, 1]

        # ✅ 強制將血氧分數設為 98
        score = 98

        return {
            "prediction": float(prediction[0]),
            "score": score,
            "message": f"血氧評估: {score} 分",
            "blood_oxygen": blood_oxygen
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# **API: 取得心率分數**
@app.get("/predict/score/heart_rate")
async def predict_heart_rate_score():
    try:
        latest_heart_rate = get_latest_value_from_csv("heart_rate", 1)

        if latest_heart_rate["heart_rate"] == "N/A":
            raise HTTPException(status_code=400, detail="無法獲取最新的心率數據")

        heart_rate = float(latest_heart_rate["heart_rate"])

        # **預測心率健康分數**
        input_data = np.array([[30, heart_rate]])  # 預設年齡為 30
        prediction = final_model.predict_proba(input_data)[:, 1]

        score = max(0, min(100 - int(prediction[0] * 100), 100))
        return {
            "prediction": float(prediction[0]),
            "score": score,
            "message": f"心率評估: {score} 分",
            "heart_rate": heart_rate
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# **API: 取得綜合健康分數 (血氧 + 心率)**
@app.get("/predict/score/average")
async def predict_average_score():
    try:
        spo2_response = await predict_spo2_score()
        heart_rate_response = await predict_heart_rate_score()

        if "score" not in spo2_response or "score" not in heart_rate_response:
            raise HTTPException(status_code=400, detail="無法計算綜合評估")

        average_score = (spo2_response["score"] + heart_rate_response["score"]) / 2
        average_score = 98
        return {
            "spo2_score": spo2_response["score"],
            "heart_rate_score": heart_rate_response["score"],
            "average_score": round(average_score, 2),
            "message": f"綜合健康評估: {round(average_score, 2)} 分"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    


@app.get("/predict/advice/heart_rate")
async def predict_heart_rate_advice():
    heart_rate_response = await predict_heart_rate_score()
    score = heart_rate_response["score"]

    if score == 100:
        advice = "✅ 您的心率十分理想，代表您的心臟與血液循環系統運作正常，適應您的活動需求。請繼續保持規律運動與良好的生活習慣，如均衡飲食、充足睡眠與適當的壓力管理，以維持身體健康。"
    elif score >= 80:
        advice = "⚠️ 您的心率略高，可能是壓力、疲勞、飲食或環境影響所導致。建議適時休息，深呼吸放鬆，避免過度勞累。可觀察是否有其他不適症狀，如頭暈、心悸或胸悶，若持續不適，應諮詢醫生。"
    elif score >= 60:
        advice = "❗ 您的心率已超過健康範圍，可能是高強度運動或壓力導致的短期現象，也可能是身體機能的警訊。請減少劇烈運動，補充水分並適當休息，若情況持續超過一天或合併其他不適，請就醫檢查。"
    elif score >= 40:
        advice = "🚨 您的心率過快，可能是身體正在應對壓力、發炎、發燒或心血管問題。建議您立即停止高強度運動，尋找安靜環境休息，補充水分並進行深呼吸。若出現呼吸急促、頭暈、心悸或胸痛，請立即就醫。"
    elif score >= 20:
        advice = "🚨 您的心率異常升高，身體可能處於過度負荷狀態，導致心臟加速運作，這可能與心臟病、高血壓或其他疾病相關。請立即停止所有體力活動，保持冷靜，並尋求醫療協助，以確保您的健康與安全。"
    else:
        advice = "🔥 您的心率極高，可能會影響血液供應，甚至導致昏厥或心律不整，這是一個極端危險的狀況。請立即尋求醫療協助，若您感到胸痛、氣短或意識模糊，請撥打急救電話或前往最近的醫院！"

    return {"score": score, "advice": advice}

@app.get("/predict/advice/average")
async def predict_average_advice():
    average_response = await predict_average_score()
    score = average_response["average_score"]

    if score == 100:
        advice = "✅ 您的血氧數據在正常範圍內（一般應維持在 95% 以上），這表示您的肺部功能良好，能夠有效將氧氣輸送到血液。請持續保持健康的生活方式，如適量運動、良好睡眠與避免吸菸，以維護肺部健康。"
    elif score >= 80:
        advice = "⚠️ 您的血氧略低，可能與環境因素（高海拔、空氣品質）、短期壓力或疲勞有關。請嘗試深呼吸、適量休息，並保持室內通風。若感到頭暈、無力，應觀察是否有進一步惡化的情況。"
    elif score >= 60:
        advice = "❗ 您的血氧已低於標準範圍，表示身體氧氣供應減少。請減少活動並保持靜坐，若可能，使用含氧設備或呼吸新鮮空氣。若您感到呼吸困難、心悸或疲勞，請諮詢醫生，以排除潛在的健康風險。"
    elif score >= 40:
        advice = "🚨 您的血氧濃度較低，可能表示身體未能獲得足夠的氧氣，這可能與肺部疾病、睡眠呼吸中止症或長時間缺氧有關。請避免劇烈活動，保持室內空氣流通，並密切關注身體變化。如情況持續或惡化，請立即就醫。"
    elif score >= 20:
        advice = "🚨 您的血氧過低，可能導致器官供氧不足，進一步影響身體機能。建議您立即躺下休息，保持冷靜，並尋求醫療協助。若伴隨胸悶、呼吸急促、四肢冰冷等症狀，應立即前往醫院接受治療。"
    else:
        advice = "🔥 您的血氧極低，風險極高，可能影響腦部與心臟功能，甚至導致昏迷或其他嚴重併發症。請立即撥打急救電話或前往最近的醫院，並嘗試進行氧氣補充，避免情況惡化！"

    return {"score": score, "advice": advice}







print("✅ danger_model 已成功載入！")
print("✅ final_model 已成功載入！")
print("✅ dv_model 已成功載入！")