# 定義數據
$data = @(
    @{
        Cp = 3
        Trestbps = 120
        Chol = 240
        Fbs = 1
        restecg = 0
        thalach = 150
        exang = 0
        oldpeak = 2
        slope = 2
        ca = 0
        thal = 3
        target = 5
    },
    @{
        Cp = 2
        Trestbps = 130
        Chol = 300
        Fbs = 0
        restecg = 1
        thalach = 170
        exang = 1
        oldpeak = 1
        slope = 1
        ca = 2
        thal = 2
        target = 0
    }
) | ConvertTo-Json -Depth 10

# 發送 POST 請求
$response = Invoke-WebRequest -Uri http://172.20.10.4:8000/data/upload/ -Method POST -Body $data -ContentType "application/json"
$response.Content | ConvertFrom-Json
