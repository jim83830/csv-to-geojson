#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
簡單的 CSV 地址轉 GeoJSON 轉換器 (使用 Mapbox Geocoding API v6)
"""

import csv
import json
import os
import re
import time
import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # 沒裝 python-dotenv 就直接讀系統環境變數

# 設定
MAPBOX_TOKEN = os.environ.get("MAPBOX_TOKEN", "")  # 從 .env 讀取
INPUT_CSV = input('請輸入 csv 檔案 (不須副檔名): ') + '.csv'              # 輸入 CSV 檔案名稱
ADDRESS_COLUMNS = ["地址", "address"]    # 地址欄位名稱（依序嘗試）
OUTPUT_FILE = f"{INPUT_CSV}".replace('.csv', '.geojson')           # 輸出檔案名稱
DELAY_SECONDS = 0.1                      # API 請求間隔 (秒)

def get_coordinates(address):
    """使用 Mapbox Geocoding API v6 取得座標"""
    # Mapbox v6 query 上限 20 tokens，砍掉「號」後面的樓層細節避免超長
    query = re.sub(r'(號).+$', r'\1', address)

    url = "https://api.mapbox.com/search/geocode/v6/forward"
    params = {
        'q': query,
        'access_token': MAPBOX_TOKEN,
        'country': 'tw',         # 限定台灣
        'language': 'zh-TW',
        'limit': 1,
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        features = data.get('features', [])
        if features:
            lng, lat = features[0]['geometry']['coordinates']
            return lat, lng
        else:
            msg = data.get('message') or '查無結果'
            print(f"無法取得座標: {address} ({msg})")
            return None, None
    except Exception as e:
        print(f"API 請求錯誤: {e}")
        return None, None

def csv_to_geojson():
    """主要轉換函數"""
    # 讀取 CSV
    with open(INPUT_CSV, 'r', encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    print(f"讀取到 {len(rows)} 筆資料")

    # 偵測地址欄位
    fieldnames = rows[0].keys() if rows else []
    address_col = next((c for c in ADDRESS_COLUMNS if c in fieldnames), None)
    if not address_col:
        print(f"錯誤：找不到地址欄位（嘗試了 {ADDRESS_COLUMNS}），實際欄位：{list(fieldnames)}")
        return
    print(f"使用地址欄位：{address_col}")

    # 建立 GeoJSON 結構
    geojson = {
        "type": "FeatureCollection",
        "features": []
    }

    success_count = 0

    # 處理每一筆地址
    for i, row in enumerate(rows, 1):
        address = row.get(address_col, '').strip()

        if not address:
            print(f"[{i}/{len(rows)}] 跳過空地址")
            continue

        print(f"[{i}/{len(rows)}] 處理: {address}")

        # 取得座標
        lat, lng = get_coordinates(address)

        if lat and lng:
            # 建立 GeoJSON Feature
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [lng, lat]  # 注意: GeoJSON 是 [經度, 緯度]
                },
                "properties": row  # 包含原始 CSV 的所有欄位
            }
            geojson["features"].append(feature)
            success_count += 1
            print(f"  ✓ 座標: ({lat:.6f}, {lng:.6f})")
        else:
            print(f"  ✗ 取得座標失敗")

        # 避免 API 限制
        time.sleep(DELAY_SECONDS)

    # 儲存結果
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as file:
        json.dump(geojson, file, indent=2, ensure_ascii=False)

    print(f"\n完成！")
    print(f"成功轉換: {success_count}/{len(rows)} 筆地址")
    print(f"GeoJSON 檔案已儲存: {OUTPUT_FILE}")

if __name__ == "__main__":
    # 檢查 Mapbox Token
    if not MAPBOX_TOKEN:
        print("請先設定 Mapbox Token！")
        print("1. 前往 https://account.mapbox.com/ 註冊（免信用卡）")
        print("2. 複製 Default public token (pk.xxx)")
        print("3. 在專案根目錄建立 .env 檔，內容：MAPBOX_TOKEN=pk.xxx")
        print("   （或設定系統環境變數 MAPBOX_TOKEN）")
        exit(1)

    csv_to_geojson()