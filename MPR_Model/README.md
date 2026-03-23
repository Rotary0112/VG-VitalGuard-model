# VG-VitalGuard-model


# 如何使用
1. 首先您需要 Clone 此專案。  
```bash
git clone https://github.com/Rotary0112/VG-VitalGuard-model.git
```
2. 接著您必須安裝所需的函式庫。  
> 請確保您的裝置中有可使用的 Python 版本。  
> 當然，您也可以建立 venv 虛擬環境或使用 Conda 後再執行。  
```bash
pip install -r requirements.txt
```
3. 您可以在 `main.py` 中修改您希望使用的IP（預設直接使用 0.0.0.0）和端口（預設為 8000）。  
4. 進入 MPR_Model 的路徑後於 Terminal 中執行 MPR_Model。  
```bash
cd MPR_Model
python main.py
```

# 建議
- 本應用程式可接收之CSV格式如下：

| timestamp | heart_rate | spo2 | temperature | pressure | altitude | x | y |
|-----------|------------|------|------------|----------|----------|---|---|
| 時間數值   | 心率數值   | 血氧數值 | 溫度數值 | 氣壓數值 | 海拔數值 | X數值 | Y數值 |
| ...      | ...        | ...  | ...        | ...      | ...      | ... | ... |
  
- 您可以搭配 [VG-VitalGuard](github.com/Rotary0112/VG-VitalGuard) 作為前端行動裝置應用程式使用。
- 當然，您也可以在不違反 [Apache License 2.0](LICENSE) 的前提下自由修改。

## 貢獻
歡迎貢獻！ 如果您發現任何錯誤或有改進建議，歡迎提出 Issues 或 Pull Requests。  

## LICENSE  
本程式採用 Apache License 2.0 授權 - 有關詳細信息，請參閱 [LICENSE](LICENSE) 文件。  
有任何疑問請洽 rotary477817@gmail.com  

${{\color{orange}{\textsf{本作品為 鄭喬予 、 陳柿妤 、 陳昱辰 與 李崧碩 用於「國立臺中科技大學人工智慧應用工程學士學位學程」畢業專題之作品，其著作權由四人共同擁有。}}}}\$  
${{\color{yellow}{\textsf{特別感謝「國立臺中科技大學人工智慧應用工程學士學位學程」蔡文宗 教授 與 江茂綸 教授 指導。}}}}\$  
