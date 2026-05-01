# 2026 黑客松 — 地址處理工具

兩支處理 CSV 地址資料的 Python 小工具，搭配使用可以把原始地址資料整理成可在地圖上呈現的 GeoJSON。

## 工具說明

### `district.py`
從 CSV 的「地址」欄位抽出**行政區**，並把地址清理到門牌號為止（去掉樓層、巷弄細節）。

- 輸入：含「地址」欄的 CSV
- 輸出：`<原檔名>_district.csv`，多一欄「行政區」
- 支援台北市、臺北市、新北市
- 自動將全形字元轉為半形

### `csv_to_geojson.py`
讀取 CSV 中的地址，呼叫 **Mapbox Geocoding API v6** 取得經緯度，輸出成 GeoJSON。

- 輸入：含「地址」或 `address` 欄的 CSV
- 輸出：`<原檔名>.geojson`
- 每筆原始 CSV 欄位都會被保留在 Feature 的 `properties` 中
- 限定台灣地區（`country=tw`）

## 環境需求

- Python 3.8+
- 套件：`requests`、`python-dotenv`（選用）

```bash
pip install requests python-dotenv
```

## 設定 Mapbox Token

`csv_to_geojson.py` 需要 Mapbox Token：

1. 到 https://account.mapbox.com/ 註冊（免信用卡）
2. 複製 Default public token（`pk.xxx` 開頭）
3. 在專案根目錄建立 `.env`：

   ```
   MAPBOX_TOKEN=pk.xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

   或直接設為系統環境變數。

## 使用方式

把要處理的 CSV 放在專案根目錄，然後：

```bash
# 抽行政區、清理地址
python district.py
# > 請輸入 CSV 檔案名稱 (不含副檔名): mydata

# 地址轉 GeoJSON
python csv_to_geojson.py
# > 請輸入 csv 檔案 (不須副檔名): mydata_district
```

建議流程：先跑 `district.py` 清理地址 → 再用清理後的檔案丟給 `csv_to_geojson.py`，地理編碼成功率會比較高。

## 備註

- 資料檔（CSV / GeoJSON / PDF）和 `.env` 都已被 `.gitignore` 排除，不會被 commit。
- Mapbox v6 query 上限 20 tokens，`csv_to_geojson.py` 會自動把「號」之後的樓層細節砍掉。
