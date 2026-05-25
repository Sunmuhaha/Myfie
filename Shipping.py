import os
import re
import asyncio
import aiohttp
import datetime
import webbrowser
import uvicorn
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse
from yarl import URL
from contextlib import asynccontextmanager

# ==========================================
# ⚙️ CONFIGURATION (ปิด VPN ก่อนรันนะสหาย!)
# ==========================================
SABUY_CONFIG = {"user": "sm7993-admin", "pass": "smart1556", "site": "SSM"}
SHIPMILE_ACCOUNTS = [
    {"email": "shipsmile1453@gmail.com", "pass": "sm1453"},
    {"email": "sm7993-admin", "pass": "smart1556"}
]

# Headers ปลอมตัวเป็นคน (ไม้ตายแก้ 403 Forbidden)
REAL_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "th-TH,th;q=0.9,en-US;q=0.8,en;q=0.7",
}

state = {"sabuy_token": None, "sabuy_expire": None, "shipmile_cookies": []}

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 COBRA API: Starting System...")
    await get_sabuy_token(force=True)
    await login_shipmile()
    yield

app = FastAPI(title="Logistics Search API v3.5", lifespan=lifespan)

# ==========================================
# 🔐 LOGIN HELPERS (แก้ 404 & 403)
# ==========================================
async def get_sabuy_token(force: bool = False):
    now = datetime.datetime.now()
    if not force and state["sabuy_token"] and state["sabuy_expire"] > now:
        return state["sabuy_token"]
    
    url = "https://int-api.sabuyspeed.in.th/merchant/v2/login" # ใช้ v2
    payload = {"username": SABUY_CONFIG["user"], "password": SABUY_CONFIG["pass"], "site_code": SABUY_CONFIG["site"]}
    
    connector = aiohttp.TCPConnector(ssl=False)
    async with aiohttp.ClientSession(connector=connector, headers=REAL_HEADERS) as session:
        try:
            async with session.post(url, json=payload, timeout=15) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    token = data.get("token") or data.get("data", {}).get("token")
                    if token:
                        state["sabuy_token"] = token
                        state["sabuy_expire"] = now + datetime.timedelta(hours=3)
                        print("✅ Sabuy: Login Success")
                        return token
                print(f"⚠️ Sabuy Login Failed: {resp.status}")
        except Exception as e: print(f"❌ Sabuy Error: {e}")
    return None

async def login_shipmile():
    url = "https://shipmileservice.com/login/ajax"
    state["shipmile_cookies"] = []
    connector = aiohttp.TCPConnector(ssl=False)
    async with aiohttp.ClientSession(connector=connector, headers=REAL_HEADERS) as session:
        for acc in SHIPMILE_ACCOUNTS:
            try:
                payload = {"mode": "login", "email": acc["email"], "password": acc["pass"], "remember": "on"}
                async with session.post(url, data=payload, timeout=10) as resp:
                    if resp.status == 200:
                        cookies = session.cookie_jar.filter_cookies(URL("https://shipmileservice.com"))
                        if cookies:
                            state["shipmile_cookies"].append("; ".join([f"{k}={v.value}" for k, v in cookies.items()]))
                            print(f"✅ Shipmile: Logged in {acc['email']}")
            except Exception as e: print(f"⚠️ Shipmile Error: {e}")
    return len(state["shipmile_cookies"]) > 0

# ==========================================
# 📡 SEARCH ENGINE (ตัวเต็ม)
# ==========================================
async def search_data(query: str, search_type: str):
    results = []
    connector = aiohttp.TCPConnector(ssl=False)
    
    # --- 1. ค้น Sabuy ---
    token = await get_sabuy_token()
    if token:
        headers = {**REAL_HEADERS, "Authorization": f"Bearer {token}"}
        async with aiohttp.ClientSession(connector=connector, headers=headers) as session:
            mode = "mobile" if search_type == "phone" else "name"
            url = f"https://int-api.sabuyspeed.in.th/merchant/v2/addressbook/search/{mode}/{query}"
            try:
                async with session.get(url, timeout=10) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        if data.get("data"): results.extend(data["data"])
            except: pass

    # --- 2. ค้น Shipmile ---
    if state["shipmile_cookies"]:
        async with aiohttp.ClientSession(connector=connector) as session:
            for cookie in state["shipmile_cookies"]:
                headers = {**REAL_HEADERS, "Cookie": cookie, "X-Requested-With": "XMLHttpRequest"}
                payload = {"abbr_key": "1", "type": "dst", ("mobile" if search_type == "phone" else "name"): query}
                try:
                    async with session.post("https://shipmileservice.com/booking/getAccountList", headers=headers, data=payload) as resp:
                        data = await resp.json()
                        items = data.get("data", {}).get("mobileItems" if search_type == "phone" else "nameItems")
                        if items: results.extend(items)
                except: pass

    return results

@app.get("/search", response_class=HTMLResponse)
async def search_html(query: str, search_type: str = "phone"):
    data = await search_data(query, search_type)
    # แสดงผลเบื้องต้น (สหายสามารถเอาโค้ดจัดหน้า HTML สวยๆ จากอันเดิมมาใส่ตรงนี้ได้)
    res_str = "".join([f"<div style='border:1px solid #ccc; margin:10px; padding:10px; border-radius:10px;'>👤 {r.get('name')}<br>📱 {r.get('mobile')}<br>🏠 {r.get('detail_address', r.get('address'))}</div>" for r in data])
    return f"<html><body style='font-family:sans-serif; padding:20px;'><h2>ผลการค้นหาสำหรับ: {query}</h2>{res_str if data else '<h3>❌ ไม่พบข้อมูล</h3>'}<br><a href='/search/ui'>กลับหน้าค้นหา</a></body></html>"

@app.get("/search/ui")
async def search_ui():
    return HTMLResponse(content="""
    <html><body style="font-family:sans-serif; text-align:center; padding-top:100px; background:#f4f4f9;">
        <h1>📦 Logistics Search API</h1>
        <input type="text" id="q" placeholder="เบอร์โทร หรือ ชื่อ" style="padding:10px; width:300px;">
        <select id="t" style="padding:10px;">
            <option value="phone">เบอร์โทร</option>
            <option value="name">ชื่อ</option>
        </select>
        <button onclick="location.href='/search?query='+document.getElementById('q').value+'&search_type='+document.getElementById('t').value" style="padding:10px; cursor:pointer;">🔍 ค้นหา</button>
    </body></html>
    """)

if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:8000/search/ui")
    uvicorn.run(app, host="127.0.0.1", port=8000)