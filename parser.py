import email
import re
from bs4 import BeautifulSoup

def extract_html_from_file(uploaded_file) -> str:
    raw = uploaded_file.read()
    name = uploaded_file.name.lower()
    if name.endswith(".mhtml") or name.endswith(".mht"):
        msg = email.message_from_bytes(raw)
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                charset = part.get_content_charset() or "utf-8"
                return part.get_payload(decode=True).decode(charset, errors="ignore")
    return raw.decode("utf-8", errors="ignore")

def parse_nbbet_page(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    title_el = soup.find("h1")
    match_title = title_el.get_text(strip=True) if title_el else ""
    teams = [el.get_text(strip=True) for el in soup.select(".sc-b96c06b4-8")]
    home_team = teams[0] if len(teams) > 0 else "Хозяева"
    away_team = teams[1] if len(teams) > 1 else "Гости"
    matches_by_tab = {"home": [], "away": [], "h2h": []}
    active_tab = "h2h"
    for idx, div in enumerate(soup.select(".sc-5c58f5bf-0.guKndB > div")):
        if "active" in (div.get("class") or []):
            active_tab = "home" if idx == 0 else ("away" if idx == 1 else "h2h")
    rows = []
    for row in soup.select("a.sc-fe59ca53-15"):
        date_divs = row.select(".sc-fe59ca53-2 div")
        date_str = ".".join(d.get_text(strip=True) for d in date_divs) if date_divs else ""
        team_divs = row.select(".sc-fe59ca53-9 div")
        t1 = team_divs[0].get_text(strip=True) if len(team_divs) > 0 else ""
        t2 = team_divs[1].get_text(strip=True) if len(team_divs) > 1 else ""
        score_blocks = row.select(".sc-fe59ca53-1 > div")
        if len(score_blocks) < 2:
            continue
        s1_spans = [s.get_text(strip=True) for s in score_blocks[0].find_all("span")]
        s2_spans = [s.get_text(strip=True) for s in score_blocks[1].find_all("span")]
        if not s1_spans or not s2_spans or not s1_spans[0].isdigit():
            continue
        rows.append({
            "date": date_str, "t1": t1, "t2": t2,
            "g1": int(s1_spans[0]), "g2": int(s2_spans[0]),
        })
    matches_by_tab[active_tab] = rows
    return {"source": "nb-bet", "title": match_title, "home": home_team, "away": away_team, "tabs": matches_by_tab}

def parse_scangoal_page(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    h1 = soup.find("h1")
    title = h1.get_text(" ", strip=True) if h1 else ""
    lines = [ln.strip() for ln in soup.get_text("\n", strip=True).split("\n") if ln.strip()]
    games = []
    for i, ln in enumerate(lines):
        m = re.fullmatch(r"(\d+)\s*:\s*(\d+)", ln)
        if m:
            date_m = re.search(r"(\d{2}\.\d{2}(?:\.\d{2,4})?)", " ".join(lines[max(0, i-3):i+3]))
            games.append({
                "date": date_m.group(1) if date_m else "",
                "t1": lines[i - 1] if i > 0 else "",
                "t2": lines[i + 1] if i + 1 < len(lines) else "",
                "g1": int(m.group(1)), "g2": int(m.group(2)),
            })
    return {"source": "scangoal", "title": title, "games": games}

def filter_last_5_years(games: list, current_year: int = 2026) -> list:
    res = []
    for g in games:
        ym = re.search(r"(\d{4})", g.get("date", ""))
        if ym and current_year - int(ym.group(1)) > 5:
            continue
        res.append(g)
    return res
