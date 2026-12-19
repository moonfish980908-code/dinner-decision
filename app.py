import streamlit as st
import pandas as pd
import requests, random, urllib.parse
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="DINNER DECISION | 今晚吃什麼？", page_icon="🍽️", layout="centered", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    #MainMenu, footer {visibility: hidden;}
    .hero-box {
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 50%, #FFA726 100%);
        padding: 2.8rem 2rem; border-radius: 24px; color: white; text-align: center;
        box-shadow: 0 12px 30px rgba(255, 107, 107, 0.3); margin-bottom: 1.5rem;
    }
    .hero-title { font-size: 2.4rem; font-weight: 800; letter-spacing: 2px; margin: 0; color: #FFF; }
    .hero-subtitle { font-size: 1.15rem; margin-top: 0.5rem; color: #FFF8F0; }
    .feature-card {
        background: #FFF9F5; border: 1px solid #FFE0CC; border-radius: 16px;
        padding: 1.1rem; text-align: center; height: 100%;
    }
    .feature-title { font-weight: 700; color: #D84315; font-size: 1rem; margin: 0.3rem 0; }
    .feature-desc { font-size: 0.85rem; color: #5D4037; }
    .sub-header {
        background: linear-gradient(90deg, #FFF3E0 0%, #FFE0B2 100%);
        padding: 1rem 1.4rem; border-radius: 16px; border-left: 6px solid #FF7043; margin-bottom: 1rem;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #FF5722 0%, #FF8A65 100%);
        border: none; border-radius: 14px; font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "cover"

tw_tz = timezone(timedelta(hours=8))
now = datetime.now(tw_tz)
weekday_names = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
today_str = f"{now.strftime('%Y/%m/%d')}（{weekday_names[now.weekday()]}） {now.strftime('%H:%M')}"

if st.session_state.page == "cover":
    st.markdown("""
    <div class="hero-box">
        <div style="font-size:3.8rem;">🍜🍣🍔🍲</div>
        <h1 class="hero-title">DINNER DECISION</h1>
        <p class="hero-subtitle">今晚的晚餐，交給現實天氣、真實地圖與命運來決定！</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center; color:#757575;'>🕒 現在台灣時間：{today_str} ｜ 📍 屏東在地美食探索系統</p>", unsafe_allow_html=True)
    
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown('<div class="feature-card"><div style="font-size:1.8rem;">🌤️</div><div class="feature-title">即時氣象感應</div><div class="feature-desc">自動讀取當下氣溫與降雨，貼近現實用餐氛圍</div></div>', unsafe_allow_html=True)
    with f2:
        st.markdown('<div class="feature-card"><div style="font-size:1.8rem;">🗺️</div><div class="feature-title">真實地圖探索</div><div class="feature-desc">連線開放地圖抓取屏東周邊真實餐廳</div></div>', unsafe_allow_html=True)
    with f3:
        st.markdown('<div class="feature-card"><div style="font-size:1.8rem;">🎲</div><div class="feature-title">驚喜突發任務</div><div class="feature-desc">一般篩選與盲抽模式，隨機觸發 5 種挑戰</div></div>', unsafe_allow_html=True)

    st.write("")
    _, btn_center, _ = st.columns([1, 2, 1])
    with btn_center:
        if st.button("🚀 開始決定今晚吃什麼 →", type="primary", use_container_width=True):
            st.session_state.page = "main"
            st.rerun()

else:
    top_col1, top_col2 = st.columns([4, 1])
    with top_col1:
        st.markdown('<div class="sub-header"><h3 style="margin:0; color:#BF360C;">🍽️ DINNER DECISION 決策控制台</h3><p style="margin:0.2rem 0 0 0; font-size:0.88rem; color:#5D4037;">設定你的位置、預算與偏好，立刻抽出今晚的命定餐廳！</p></div>', unsafe_allow_html=True)
    with top_col2:
        st.write("")
        if st.button("🏠 回封面", use_container_width=True):
            st.session_state.page = "cover"
            st.rerun()

    BACKUP_RESTAURANTS = [
        {"name": "民族路夜市 - 正老牌屏東肉圓", "category": "中式 / 傳統小吃", "opening_hours": "09:30 - 22:00", "lat": 22.6716, "lon": 120.4878},
        {"name": "民族路夜市 - 上讚肉圓 / 鱔魚意麵", "category": "中式 / 麵食小吃", "opening_hours": "11:00 - 22:30", "lat": 22.6712, "lon": 120.4876},
        {"name": "屏東太平洋百貨 - 瓦城泰國料理", "category": "泰式 / 聚餐餐廳", "opening_hours": "11:00 - 22:00", "lat": 22.6736, "lon": 120.4879},
        {"name": "屏東太平洋百貨 - 藏壽司 Kura Sushi", "category": "日式 / 迴轉壽司", "opening_hours": "11:00 - 22:00", "lat": 22.6738, "lon": 120.4881},
        {"name": "屏東驛站商場 - 杏子日式豬排", "category": "日式 / 定食套餐", "opening_hours": "11:00 - 22:00", "lat": 22.6693, "lon": 120.4862},
        {"name": "屏東驛站商場 - 兩餐韓國年糕火鍋", "category": "韓式 / 火鍋吃到飽", "opening_hours": "11:00 - 22:00", "lat": 22.6695, "lon": 120.4864},
        {"name": "築間幸福鍋物（屏東中正店）", "category": "中式 / 個人小火鍋", "opening_hours": "11:00 - 02:30", "lat": 22.6745, "lon": 120.4888},
        {"name": "麥當勞（屏東逢甲店）", "category": "西式 / 速食套餐", "opening_hours": "24 小時營業", "lat": 22.6708, "lon": 120.4871},
        {"name": "義式屋古拉爵（屏東太平洋店）", "category": "西式 / 義大利麵披薩", "opening_hours": "11:00 - 22:00", "lat": 22.6735, "lon": 120.4880},
        {"name": "隆賓汕頭火鍋（屏東夜市）", "category": "中式 / 傳統汕頭火鍋", "opening_hours": "11:30 - 23:30", "lat": 22.6710, "lon": 120.4875},
    ]

    AREA_BACKUPS = {
        "屏東火車站 / 太平洋百貨周邊": BACKUP_RESTAURANTS,
        "屏東市區 / 屏東公園周邊": BACKUP_RESTAURANTS,
        "屏東大學（民生校區）周邊": [
            {"name": "民生路 - 屏東大學周邊平價義大利麵", "category": "西式 / 義大利麵", "opening_hours": "11:00 - 20:30", "lat": 22.6668, "lon": 120.5028},
            {"name": "林森路 - 韓式石鍋拌飯 / 部隊鍋", "category": "韓式 / 鍋物飯類", "opening_hours": "11:00 - 21:00", "lat": 22.6685, "lon": 120.5015},
            {"name": "民生路 - 日式豚骨拉麵 / 咖哩飯", "category": "日式 / 拉麵咖哩", "opening_hours": "11:30 - 21:00", "lat": 22.6662, "lon": 120.5035},
            {"name": "屏大周邊 - 泰式打拋豬 / 椒麻雞飯", "category": "泰式 / 簡餐飯類", "opening_hours": "11:00 - 20:30", "lat": 22.6675, "lon": 120.5018},
            {"name": "民生路 - 麥當勞（屏東民生餐廳）", "category": "西式 / 速食套餐", "opening_hours": "06:00 - 00:00", "lat": 22.6658, "lon": 120.5042},
            {"name": "林森路 - 八方雲集鍋貼水餃專賣店", "category": "中式 / 麵食水餃", "opening_hours": "10:30 - 21:30", "lat": 22.6690, "lon": 120.5008},
            {"name": "民生路 - 廣東粥 / 鍋燒意麵專賣", "category": "中式 / 粥品麵食", "opening_hours": "11:00 - 22:00", "lat": 22.6665, "lon": 120.5031},
            {"name": "屏大周邊 - 個人小火鍋 / 臭臭鍋", "category": "中式 / 火鍋套餐", "opening_hours": "11:00 - 22:30", "lat": 22.6670, "lon": 120.5022},
        ],
        "東港鎮市區 / 華僑市場周邊": [
            {"name": "東港華僑市場 - 漁郎生魚片 / 日式丼飯", "category": "日式 / 壽司生魚片", "opening_hours": "11:00 - 19:30", "lat": 22.4648, "lon": 120.4452},
            {"name": "東港光復路 - 林記肉粿（東港在地小吃）", "category": "中式 / 在地小吃", "opening_hours": "09:00 - 15:00", "lat": 22.4682, "lon": 120.4510},
            {"name": "東港光復路 - 阿仁海鮮餐廳 / 海產熱炒", "category": "中式 / 海鮮快炒", "opening_hours": "11:00 - 21:00", "lat": 22.4685, "lon": 120.4515},
            {"name": "東港中正路 - 佳吉飲料店（東港烤饅頭宵夜）", "category": "中式 / 宵夜點心", "opening_hours": "17:00 - 02:00", "lat": 22.4665, "lon": 120.4492},
            {"name": "東港中山路 - 麥當勞（東港中山餐廳）", "category": "西式 / 速食套餐", "opening_hours": "24 小時營業", "lat": 22.4690, "lon": 120.4525},
            {"name": "東港鎮市區 - 泰式南洋料理 / 河粉簡餐", "category": "泰式 / 麵食飯類", "opening_hours": "11:00 - 20:30", "lat": 22.4672, "lon": 120.4498},
            {"name": "東港鎮市區 - 韓式銅盤烤肉 / 部隊鍋", "category": "韓式 / 鍋物燒肉", "opening_hours": "11:00 - 21:00", "lat": 22.4680, "lon": 120.4520},
        ]
    }

    @st.cache_data(ttl=120)
    def fetch_osm_restaurants(lat, lon, radius_m, area_name):
        s1 = "https://" + "overpass-api" + ".de/api/interpreter"
        s2 = "https://" + "overpass.kumi" + ".systems/api/interpreter"
        s3 = "https://" + "maps.mail" + ".ru/osm/tools/overpass/api/interpreter"
        actual_radius = max(radius_m, 1800) if ("東港" in area_name or "屏東大學" in area_name) else radius_m
        q_str = f'[out:json][timeout:20];(node["amenity"~"restaurant|fast_food|cafe"]["name"](around:{actual_radius},{lat},{lon});way["amenity"~"restaurant|fast_food|cafe"]["name"](around:{actual_radius},{lat},{lon}););out center;'
        for server_url in [s1, s2, s3]:
            try:
                res = requests.post(server_url, data={"data": q_str}, headers={"User-Agent": "Mozilla/5.0 DinnerApp/1.0"}, timeout=20)
                if res.status_code == 200:
                    places = []
                    for el in res.json().get("elements", []):
                        tags = el.get("tags", {})
                        name = tags.get("name")
                        if not name: continue
                        p_lat = el.get("lat") or el.get("center", {}).get("lat")
                        p_lon = el.get("lon") or el.get("center", {}).get("lon")
                        am = tags.get("amenity", "")
                        cuisine = tags.get("cuisine", "")
                        cat = "速食 / 小吃" if am == "fast_food" else ("咖啡廳 / 輕食" if am == "cafe" else (f"餐廳（{cuisine}）" if cuisine else "一般餐廳"))
                        places.append({"name": name, "category": cat, "opening_hours": tags.get("opening_hours", "依現場或 Google 地圖為準"), "lat": p_lat, "lon": p_lon})
                    df_live = pd.DataFrame(places).drop_duplicates(subset=["name"])
                    if not df_live.empty: return df_live, "live"
            except Exception:
                continue
        return pd.DataFrame(AREA_BACKUPS.get(area_name, BACKUP_RESTAURANTS)), "backup"
    import math

    def calc_distance_m(lat1, lon1, lat2, lon2):
        R = 6371000
        p1, p2 = math.radians(lat1), math.radians(lat2)
        dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
        a = math.sin(dp / 2)**2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2)**2
        return int(2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a)))

    area_options = {
        "屏東火車站 / 太平洋百貨周邊": (22.6693, 120.4862),
        "屏東市區 / 屏東公園周邊": (22.6762, 120.4885),
        "屏東大學（民生校區）周邊": (22.6672, 120.5025),
        "東港鎮市區 / 華僑市場周邊": (22.4675, 120.4495),
    }

    col1, col2 = st.columns(2)
    with col1: selected_area = st.selectbox("📍 選擇搜尋區域", list(area_options.keys()))
    with col2: radius = st.slider("搜尋半徑（公尺）", 500, 3000, 1500, 250)

    lat, lon = area_options[selected_area]
    try:
        w_base = "https://" + "api.open-meteo" + ".com/v1/forecast"
        w_url = f"{w_base}?latitude={lat}&longitude={lon}&current=temperature_2m,precipitation"
        w_res = requests.get(w_url, timeout=5).json()
        temp, rain = w_res["current"]["temperature_2m"], w_res["current"]["precipitation"]
    except Exception:
        temp, rain = None, None

    status_text = f"🕒 **現在時間**：{today_str}"
    if temp is not None:
        w_icon = "🌧️ 下雨中" if rain > 0 else ("🥶 偏涼" if temp <= 20 else "☀️ 舒適")
        status_text += f" ｜ 🌡️ **即時氣溫**：{temp}°C（{w_icon}）"
    st.info(status_text)

    with st.spinner(f"正在搜尋「{selected_area}」方圓 {radius} 公尺內的真實餐廳..."):
        df, source_type = fetch_osm_restaurants(lat, lon, radius, selected_area)

    # 計算每間店與搜尋中心點的真實距離（公尺），並嚴格依照滑桿半徑過濾與排序
    df["distance_m"] = df.apply(lambda r: calc_distance_m(lat, lon, r["lat"], r["lon"]), axis=1)
    df = df[df["distance_m"] <= radius].sort_values("distance_m").reset_index(drop=True)

    if source_type == "live":
        st.success(f"✅ 已即時從開放地圖找到 **{len(df)} 間**在 {radius} 公尺內的當地真實店家！")
    else:
        st.info(f"📡 開放地圖尖峰忙碌中，已自動切換為「**{selected_area.split(' ')[0]}在地精選餐廳庫**」（{radius} 公尺內共 **{len(df)} 間**）！")

    st.divider()
    st.markdown("### 🎯 條件與情境設定")

    c1, c2 = st.columns(2)
    with c1: budget = st.selectbox("💰 每人預算篩選", ["不限預算", "100 元以下（銅板小吃）", "100 - 250 元（平價正餐）", "250 - 500 元（聚餐享受）", "500 元以上（豪華大餐）"])
    with c2: people = st.number_input("👥 用餐人數（人）", 1, 20, 1, 1)

    c3, c4 = st.columns(2)
    with c3: cuisine_choice = st.selectbox("🌏 料理風格選擇", ["全部料理", "中式", "日式", "韓式", "西式", "泰式"])
    with c4: meal_type = st.selectbox("🍜 主食類型選擇", ["不拘", "飯類", "麵食", "套餐 / 鍋物 / 速食"])

    c5, c6 = st.columns(2)
    with c5: keyword = st.text_input("🔎 關鍵字搜尋（選填）", "")
    with c6: mode = st.radio("🎲 抽籤模式", ["一般模式（照條件篩選）", "驚喜模式（無視條件盲抽＋突發事件）"], index=0)

    is_evening = now.hour >= 17 or now.hour < 4
    filter_brunch = st.checkbox("🕒 智慧時段過濾（晚上 17:00 後自動排除早餐店、早午餐）", value=is_evening)

    filtered_df = df.copy()
    if filter_brunch and is_evening:
        brunch_kw = "早餐|早午餐|晨間|美而美|美芝城|弘爺|麥味登|拉亞|瑞麟|早安|Brunch|Breakfast"
        filtered_df = filtered_df[~filtered_df["name"].str.contains(brunch_kw, case=False, na=False)]

    no_exact_match = False
    if mode.startswith("一般模式"):
        if keyword:
            filtered_df = filtered_df[filtered_df["name"].str.contains(keyword, case=False, na=False)]
        
        c_kw = {
            "中式": "中|台|飯|麵|小吃|鍋|餃|鴨|雞|牛|滷|粥|肉圓|肉粿|熱炒|快炒|便當|燒臘|羊肉|意麵|陽春麵|牛肉麵|水餃|八方|四海|清粥|豆漿|汕頭|薑母鴨|鵝肉|海鮮|饅頭",
            "日式": "日|拉麵|壽司|丼|咖哩|定食|豬排|居酒屋|烏龍|串燒|燒肉|抹茶|關東煮|生魚片|和食|吉野家|すき家|爭鮮|藏壽司|大戶屋",
            "韓式": "韓|烤肉|部隊鍋|石鍋|炸雞|泡菜|年糕|首爾|釜山|大邱|春川|銅盤|豆腐鍋|兩餐|起家雞|韓昭洲",
            "西式": "西|牛排|義大利麵|披薩|漢堡|咖啡|麥當勞|肯德基|義式|鐵板燒|三明治|吐司|潛艇堡|必勝客|達美樂|摩斯|丹丹|Cafe|Pasta|Pizza|Burger",
            "泰式": "泰|南洋|越|河粉|瓦城|酸辣|椒麻雞|打拋|雲南|緬甸|叻沙|咖哩"
        }
        if cuisine_choice != "全部料理":
            kw = c_kw[cuisine_choice]
            filtered_df = filtered_df[filtered_df["name"].str.contains(kw, case=False, na=False) | filtered_df["category"].str.contains(kw, case=False, na=False)]

        m_kw = {
            "飯類": "飯|丼|便當|咖哩|粥|壽司|肉圓|肉粿|燒臘|魯肉|滷肉|炒飯|焗烤|石鍋",
            "麵食": "麵|拉麵|烏龍|河粉|義大利麵|水餃|意麵|鍋燒|米粉|冬粉|粄條|Pasta",
            "套餐 / 鍋物 / 速食": "鍋|套餐|牛排|速食|麥當勞|肯德基|摩斯|丹丹|定食|豬排|炸雞|鐵板燒|披薩|漢堡|吃到飽"
        }
        if meal_type != "不拘":
            mkw = m_kw[meal_type]
            filtered_df = filtered_df[filtered_df["name"].str.contains(mkw, case=False, na=False) | filtered_df["category"].str.contains(mkw, case=False, na=False)]
        black_list = ["御見日式小火鍋"]
        filtered_df = filtered_df[~filtered_df["name"].isin(black_list)]

        if filtered_df.empty:
            no_exact_match = True

    events = [
        "⚡ 【突發事件 1：大胃王挑戰】今天食慾大開！每人必須多點一份小菜或升級大份套餐！",
        "🥤 【突發事件 2：飲料自由日】不管吃什麼，回程一定要順路買一杯手搖飲犒賞自己！",
        "🤝 【突發事件 3：猜拳買單王】同行的人猜拳決定誰去排隊點餐（或請大家喝飲料）！",
        "🆕 【突發事件 4：踩點冒險家】到店後不准點平常最常吃的品項，必須點菜單上沒吃過的菜色！",
        "📸 【突發事件 5：美食評論家】餐點上桌後先拍一張照，並給這頓晚餐打一個 1～10 分的分數！"
    ]

    if "picked_place" not in st.session_state: st.session_state.picked_place = None
    if "picked_event" not in st.session_state: st.session_state.picked_event = None

    def draw_dinner():
        if not filtered_df.empty:
            st.session_state.picked_place = filtered_df.sample(1).iloc[0]
            st.session_state.picked_event = random.choice(events) if (mode.startswith("驚喜模式") or random.random() < 0.4) else None
        else:
            st.session_state.picked_place = None

    st.divider()
    btn1, btn2 = st.columns([3, 1])
    with btn1:
        if st.button("🎲 幫我決定今晚吃什麼！", type="primary", use_container_width=True):
            draw_dinner()
            if not no_exact_match: st.balloons()
    with btn2:
        if st.button("🔄 再抽一次", use_container_width=True):
            draw_dinner()

    if no_exact_match and mode.startswith("一般模式"):
        st.warning(f"😢 在 **{radius} 公尺**範圍內沒有同時符合「**{cuisine_choice} ＋ {meal_type}**」的店家，試著把**搜尋半徑拉大**，或直接點下方按鈕用 Google 地圖搜尋！")
        area_short = selected_area.split(" ")[0]
        search_terms = f"{area_short} {cuisine_choice if cuisine_choice != '全部料理' else ''} {meal_type if meal_type != '不拘' else '美食'}"
        g_search = "https://" + "www.google" + f".com/maps/search/?api=1&query={urllib.parse.quote(search_terms)}"
        st.link_button(f"🔍 直接在 Google 地圖搜尋「{search_terms.strip()}」", g_search)
    elif st.session_state.picked_place is not None:
        choice = st.session_state.picked_place
        st.success(f"🎉 今晚就去吃：**{choice['name']}**（距離約 **{choice['distance_m']} 公尺**）")
        st.write(f"🏷️ **類型**：{choice['category']} ｜ 👥 **人數**：{people} 人 ｜ 💰 **設定預算**：{budget}")
        st.write(f"🕒 **地圖標註營業時間**：`{choice['opening_hours']}`")
        if st.session_state.picked_event: st.warning(st.session_state.picked_event)
        area_short = selected_area.split(" ")[0]
        q_txt = urllib.parse.quote(f"{choice['name']} {area_short}")
        g_base = "https://" + "www.google" + ".com/maps/search/"
        st.link_button("🗺️ 點此在 Google 地圖查看最新營業狀態、價位與評論", f"{g_base}?api=1&query={q_txt}")
        st.map(pd.DataFrame({"lat": [choice["lat"]], "lon": [choice["lon"]]}), zoom=16)

    with st.expander(f"📋 查看 {radius} 公尺內符合條件的 {len(filtered_df)} 間真實店家（依距離由近到遠排列）"):
        st.dataframe(filtered_df[["name", "distance_m", "category", "opening_hours"]].rename(columns={"distance_m": "距離(公尺)"}), use_container_width=True, hide_index=True)

