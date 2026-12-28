import streamlit as st
import pandas as pd
from parser import extract_html_from_file, parse_nbbet_page, parse_scangoal_page, filter_last_5_years
from engine import run_quadro70

st.set_page_config(page_title="Квадро 70", layout="wide")
st.title("🎯 Система «Квадро 70»")
st.caption("Строгий фильтр ≥ 70% по 4 слоям + срез свежей волны (5 игр) + анти-жадный сборщик")

sport = st.radio("Режим расчёта:", ["Футбол (90 мин)", "Хоккей (60 мин основного времени)"], horizontal=True)
uploaded_files = st.file_uploader("Загрузите файлы со страниц ScanGoal и nb-bet (.mhtml / .html)", type=["mhtml", "mht", "html", "htm"], accept_multiple_files=True)

if uploaded_files:
    nbbet_data, scangoal_data = [], []
    for f in uploaded_files:
        html = extract_html_from_file(f)
        if "nb-bet.com" in html:
            nbbet_data.append(parse_nbbet_page(html))
        elif "scangoal.ru" in html:
            scangoal_data.append(parse_scangoal_page(html))
    home_name = nbbet_data[0]["home"] if nbbet_data else "Хозяева"
    away_name = nbbet_data[0]["away"] if nbbet_data else "Гости"
    st.subheader(f"Матч: {home_name} — {away_name}")
    l1_raw, l2_raw, h2h_raw = [], [], []
    for item in nbbet_data:
        if item["tabs"]["home"]: l1_raw = item["tabs"]["home"]
        if item["tabs"]["away"]: l2_raw = item["tabs"]["away"]
        if item["tabs"]["h2h"]: h2h_raw = filter_last_5_years(item["tabs"]["h2h"])
    l1_games = [{"gf": g["g1"] if home_name.lower() in g["t1"].lower() else g["g2"], "ga": g["g2"] if home_name.lower() in g["t1"].lower() else g["g1"]} for g in l1_raw[:10]]
    l2_games = [{"gf": g["g1"] if away_name.lower() in g["t1"].lower() else g["g2"], "ga": g["g2"] if away_name.lower() in g["t1"].lower() else g["g1"]} for g in l2_raw[:10]]
    h2h_games = [{"h": g["g1"] if home_name.lower() in g["t1"].lower() else g["g2"], "a": g["g2"] if home_name.lower() in g["t1"].lower() else g["g1"]} for g in h2h_raw]
    l4_h, l4_a = [], []
    for sg in scangoal_data:
        if home_name.lower() in sg["title"].lower() and "vs" not in sg["title"].lower():
            for g in sg["games"]:
                if away_name.lower() in g["t1"].lower() or away_name.lower() in g["t2"].lower(): continue
                if home_name.lower() in g["t1"].lower(): l4_h.append({"gf": g["g1"], "ga": g["g2"]})
                elif home_name.lower() in g["t2"].lower(): l4_h.append({"gf": g["g2"], "ga": g["g1"]})
        elif away_name.lower() in sg["title"].lower() and "vs" not in sg["title"].lower():
            for g in sg["games"]:
                if home_name.lower() in g["t1"].lower() or home_name.lower() in g["t2"].lower(): continue
                if away_name.lower() in g["t1"].lower(): l4_a.append({"gf": g["g1"], "ga": g["g2"]})
                elif away_name.lower() in g["t2"].lower(): l4_a.append({"gf": g["g2"], "ga": g["g1"]})
    if not l4_h: l4_h = l1_games
    if not l4_a: l4_a = l2_games
    st.info(f"Выборки: Слой 1 = {len(l1_games)} | Слой 2 = {len(l2_games)} | H2H = {len(h2h_games)} | Слой 4 = {len(l4_h)} / {len(l4_a)}")
    if l1_games and l2_games:
        res = run_quadro70(l1_games, l2_games, h2h_games, l4_h, l4_a)
        st.subheader("🟢 Зелёное ядро (≥ 70% на каждом слое)")
        if res["strict"]:
            df = pd.DataFrame(res["strict"])[["label", "s1", "s2", "s3", "s4_h", "s4_a", "avg", "wave_5", "trend"]]
            df.columns = ["Рынок", "Слой 1%", "Слой 2%", "H2H%", "Слой 4 Хоз%", "Слой 4 Гост%", "Средний%", "Посл. 5%", "Волна"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        st.subheader("⚡ Лучшие анти-жадные сборки (≥ 82%)")
        for c in res["combos"]:
            st.success(f"**{c['pair']}** — средний проход: **{c['score']}%**")
