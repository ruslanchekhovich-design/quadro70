from itertools import combinations

MARKET_LABELS = {
    "1X": "1Х (Хозяева не проиграют)", "X2": "Х2 (Гости не проиграют)",
    "12": "12 (Не будет ничьей)", "P1": "П1 (Победа хозяев)", "P2": "П2 (Победа гостей)",
    "TB_0.5": "Тотал больше 0.5", "TB_1.5": "Тотал больше 1.5", "TB_2.5": "Тотал больше 2.5",
    "TB_3.5": "Тотал больше 3.5", "TB_4.5": "Тотал больше 4.5", "TB_5.5": "Тотал больше 5.5",
    "TM_2.5": "Тотал меньше 2.5", "TM_3.5": "Тотал меньше 3.5", "TM_4.5": "Тотал меньше 4.5",
    "TM_5.5": "Тотал меньше 5.5", "TM_6.5": "Тотал меньше 6.5", "TM_7.5": "Тотал меньше 7.5",
    "OZ_YES": "Обе команды забьют — Да",
    "IT1_B_0.5": "ИТ1 Больше 0.5", "IT1_B_1.5": "ИТ1 Больше 1.5",
    "IT1_M_1.5": "ИТ1 Меньше 1.5", "IT1_M_2.5": "ИТ1 Меньше 2.5", "IT1_M_3.5": "ИТ1 Меньше 3.5",
    "IT2_B_0.5": "ИТ2 Больше 0.5", "IT2_B_1.5": "ИТ2 Больше 1.5",
    "IT2_M_1.5": "ИТ2 Меньше 1.5", "IT2_M_2.5": "ИТ2 Меньше 2.5", "IT2_M_3.5": "ИТ2 Меньше 3.5",
    "F1_+1.5": "Фора 1 (+1.5)", "F1_+2.5": "Фора 1 (+2.5)",
    "F2_+1.5": "Фора 2 (+1.5)", "F2_+2.5": "Фора 2 (+2.5)",
}

def evaluate_team_games(games: list, team_role: str) -> dict:
    n = len(games)
    if n == 0:
        return {}
    counts = {k: 0 for k in MARKET_LABELS}
    for g in games:
        gf, ga = g["gf"], g["ga"]
        tot = gf + ga
        if team_role == "home":
            if gf > ga: counts["P1"] += 1; counts["1X"] += 1; counts["12"] += 1
            elif gf == ga: counts["1X"] += 1
            else: counts["12"] += 1
            if gf >= 1: counts["IT1_B_0.5"] += 1
            if gf >= 2: counts["IT1_B_1.5"] += 1
            if gf <= 1: counts["IT1_M_1.5"] += 1
            if gf <= 2: counts["IT1_M_2.5"] += 1
            if gf <= 3: counts["IT1_M_3.5"] += 1
            if gf - ga > -1.5: counts["F1_+1.5"] += 1
            if gf - ga > -2.5: counts["F1_+2.5"] += 1
            if ga <= 1: counts["IT2_M_1.5"] += 1
            if ga <= 2: counts["IT2_M_2.5"] += 1
            if ga <= 3: counts["IT2_M_3.5"] += 1
            if ga - gf > -1.5: counts["F2_+1.5"] += 1
            if ga - gf > -2.5: counts["F2_+2.5"] += 1
        else:
            if gf > ga: counts["P2"] += 1; counts["X2"] += 1; counts["12"] += 1
            elif gf == ga: counts["X2"] += 1
            else: counts["12"] += 1
            if gf >= 1: counts["IT2_B_0.5"] += 1
            if gf >= 2: counts["IT2_B_1.5"] += 1
            if gf <= 1: counts["IT2_M_1.5"] += 1
            if gf <= 2: counts["IT2_M_2.5"] += 1
            if gf <= 3: counts["IT2_M_3.5"] += 1
            if gf - ga > -1.5: counts["F2_+1.5"] += 1
            if gf - ga > -2.5: counts["F2_+2.5"] += 1
            if ga <= 1: counts["IT1_M_1.5"] += 1
            if ga <= 2: counts["IT1_M_2.5"] += 1
            if ga <= 3: counts["IT1_M_3.5"] += 1
            if ga - gf > -1.5: counts["F1_+1.5"] += 1
            if ga - gf > -2.5: counts["F1_+2.5"] += 1
        if tot >= 1: counts["TB_0.5"] += 1
        if tot >= 2: counts["TB_1.5"] += 1
        if tot >= 3: counts["TB_2.5"] += 1
        if tot >= 4: counts["TB_3.5"] += 1
        if tot >= 5: counts["TB_4.5"] += 1
        if tot >= 6: counts["TB_5.5"] += 1
        if tot <= 2: counts["TM_2.5"] += 1
        if tot <= 3: counts["TM_3.5"] += 1
        if tot <= 4: counts["TM_4.5"] += 1
        if tot <= 5: counts["TM_5.5"] += 1
        if tot <= 6: counts["TM_6.5"] += 1
        if tot <= 7: counts["TM_7.5"] += 1
        if gf >= 1 and ga >= 1: counts["OZ_YES"] += 1
    return {k: round(v * 100.0 / n, 1) for k, v in counts.items()}

def evaluate_h2h_games(h2h_games: list) -> dict:
    n = len(h2h_games)
    if n == 0:
        return {}
    counts = {k: 0 for k in MARKET_LABELS}
    for g in h2h_games:
        h, a = g["h"], g["a"]
        tot = h + a
        if h > a: counts["P1"] += 1; counts["1X"] += 1; counts["12"] += 1
        elif h == a: counts["1X"] += 1; counts["X2"] += 1
        else: counts["P2"] += 1; counts["X2"] += 1; counts["12"] += 1
        if tot >= 1: counts["TB_0.5"] += 1
        if tot >= 2: counts["TB_1.5"] += 1
        if tot >= 3: counts["TB_2.5"] += 1
        if tot >= 4: counts["TB_3.5"] += 1
        if tot >= 5: counts["TB_4.5"] += 1
        if tot >= 6: counts["TB_5.5"] += 1
        if tot <= 2: counts["TM_2.5"] += 1
        if tot <= 3: counts["TM_3.5"] += 1
        if tot <= 4: counts["TM_4.5"] += 1
        if tot <= 5: counts["TM_5.5"] += 1
        if tot <= 6: counts["TM_6.5"] += 1
        if tot <= 7: counts["TM_7.5"] += 1
        if h >= 1 and a >= 1: counts["OZ_YES"] += 1
        if h >= 1: counts["IT1_B_0.5"] += 1
        if h >= 2: counts["IT1_B_1.5"] += 1
        if h <= 1: counts["IT1_M_1.5"] += 1
        if h <= 2: counts["IT1_M_2.5"] += 1
        if h <= 3: counts["IT1_M_3.5"] += 1
        if a >= 1: counts["IT2_B_0.5"] += 1
        if a >= 2: counts["IT2_B_1.5"] += 1
        if a <= 1: counts["IT2_M_1.5"] += 1
        if a <= 2: counts["IT2_M_2.5"] += 1
        if a <= 3: counts["IT2_M_3.5"] += 1
        if h - a > -1.5: counts["F1_+1.5"] += 1
        if h - a > -2.5: counts["F1_+2.5"] += 1
        if a - h > -1.5: counts["F2_+1.5"] += 1
        if a - h > -2.5: counts["F2_+2.5"] += 1
    return {k: round(v * 100.0 / n, 1) for k, v in counts.items()}

def run_quadro70(l1_games, l2_games, h2h_games, l4_home_games, l4_away_games):
    s1 = evaluate_team_games(l1_games, "home")
    s2 = evaluate_team_games(l2_games, "away")
    s3 = evaluate_h2h_games(h2h_games) if len(h2h_games) >= 3 else {}
    s4_h = evaluate_team_games(l4_home_games, "home")
    s4_a = evaluate_team_games(l4_away_games, "away")
    wave1 = evaluate_team_games(l1_games[:5], "home")
    wave2 = evaluate_team_games(l2_games[:5], "away")
    strict_passed = []
    for key, label in MARKET_LABELS.items():
        if key in ("1X", "P1"):
            vals = [s1.get(key, 0), s4_h.get(key, 0)] + ([s3.get(key, 0)] if s3 else [])
        elif key in ("X2", "P2"):
            vals = [s2.get(key, 0), s4_a.get(key, 0)] + ([s3.get(key, 0)] if s3 else [])
        else:
            vals = [s1.get(key, 0), s2.get(key, 0), s4_h.get(key, 0), s4_a.get(key, 0)] + ([s3.get(key, 0)] if s3 else [])
        if vals and min(vals) >= 70.0:
            avg_pct = round(sum(vals) / len(vals), 1)
            w_avg = round((wave1.get(key, 0) + wave2.get(key, 0)) / 2, 1)
            trend_status = "Горячий (≥80% в посл. 5)" if w_avg >= 80 else ("Остывающий (<60% в посл. 5)" if w_avg < 60 else "Ровный")
            strict_passed.append({
                "key": key, "label": label, "s1": s1.get(key, 0), "s2": s2.get(key, 0),
                "s3": s3.get(key, None), "s4_h": s4_h.get(key, 0), "s4_a": s4_a.get(key, 0),
                "avg": avg_pct, "wave_5": w_avg, "trend": trend_status,
            })
    strict_passed.sort(key=lambda x: x["avg"], reverse=True)
    top_pool = [m for m in strict_passed if m["avg"] >= 82.0 and "Остывающий" not in m["trend"] and m["key"] not in ("TB_0.5", "TM_7.5")]
    combos = []
    for a, b in combinations(top_pool, 2):
        if ("TB_" in a["key"] and "TM_" in b["key"]) or ("TM_" in a["key"] and "TB_" in b["key"]):
            if abs(float(a["key"].split("_")[1]) - float(b["key"].split("_")[1])) <= 1.5:
                continue
        combos.append({"pair": f"{a['label']}  +  {b['label']}", "score": round((a["avg"] + b["avg"]) / 2, 1)})
    combos.sort(key=lambda x: x["score"], reverse=True)
    return {"strict": strict_passed, "combos": combos[:5]}
