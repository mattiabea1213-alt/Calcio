import streamlit as st
import pandas as pd
import numpy as np
import requests
from scipy.stats import poisson
from datetime import datetime, timedelta, timezone

ICONA_SVG = "data:image/svg+xml,%3Csvg xmlns='http://w3.org' viewBox='0 0 512 512'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%23059669'/%3E%3Cstop offset='100%25' stop-color='%23020617'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='512' height='512' rx='110' fill='url(%23g)' stroke='%23fbbf24' stroke-width='18'/%3E%3Ctext x='256' y='275' font-size='170' text-anchor='middle'%3E%E2%9A%BD%3C/text%3E%3Ctext x='256' y='415' font-family='Arial,sans-serif' font-weight='900' font-size='56' fill='%23fbbf24' text-anchor='middle' letter-spacing='3'%3ETITAN PRO%3C/text%3E%3C/svg%3E"

st.set_page_config(page_title="Titan Calcio Pro", page_icon=ICONA_SVG, layout="wide")

st.markdown(f"""
<link rel="apple-touch-icon" href="{ICONA_SVG}">
<link rel="icon" type="image/svg+xml" href="{ICONA_SVG}">
<style>
header[data-testid="stHeader"], #MainMenu, footer, .stAppDeployButton, div[data-testid="stToolbar"] {{ display: none !important; }}
.block-container {{ padding-top: 0.9rem !important; }}
.stApp {{ background: radial-gradient(circle at top right, #064e3b 0%, #050811 45%, #03050a 100%) !important; color: #ffffff !important; }}
label, label p, .stWidgetLabel p, div[data-testid="stWidgetLabel"] p {{ color: #ffffff !important; font-weight: 700 !important; font-size: 14px !important; }}
div[data-testid="stExpander"] details summary {{ background: linear-gradient(90deg, #131c31 0%, #1e293b 100%) !important; color: #ffffff !important; border: 1.5px solid #334155 !important; border-radius: 14px !important; padding: 14px !important; }}
div[data-testid="stExpander"] details summary p {{ color: #ffffff !important; font-weight: 800 !important; font-size: 15px !important; }}
button[kind="secondary"] {{ background: rgba(19, 28, 49, 0.9) !important; color: #ffffff !important; border: 1.5px solid #10b981 !important; }}
button[kind="secondary"] p {{ color: #ffffff !important; font-weight: 800 !important; }}
pre, code {{ background-color: #0f172a !important; color: #e2e8f0 !important; border: 1px solid #334155 !important; }}
.hero-wow {{ background: linear-gradient(135deg, rgba(6,78,59,0.92) 0%, rgba(15,23,42,0.96) 65%, rgba(120,53,15,0.6) 100%); padding: 22px 18px; border-radius: 22px; border: 2px solid #10b981; box-shadow: 0 0 35px rgba(16,185,129,0.28); margin-bottom: 16px; }}
.hero-badge {{ display: inline-block; background: rgba(251,191,36,0.2); border: 1px solid #fbbf24; color: #fde68a; font-size: 11px; font-weight: 900; padding: 3px 10px; border-radius: 20px; letter-spacing: 1px; margin-bottom: 6px; }}
.hero-title {{ font-size: 26px; font-weight: 900; color: #ffffff; margin: 0; }}
.hero-sub {{ font-size: 13px; color: #a7f3d0; margin-top: 5px; }}
.kpi-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; margin-bottom: 14px; }}
.kpi-card {{ background: rgba(15,23,42,0.85); border: 1px solid #263552; border-radius: 14px; padding: 10px 6px; text-align: center; }}
.card-pro {{ background: linear-gradient(180deg, #0f172a 0%, #090d16 100%); border: 1.5px solid #263552; border-radius: 18px; padding: 16px; margin-bottom: 16px; }}
.card-win {{ background: linear-gradient(180deg, #064e3b 0%, #090d16 100%); border: 2px solid #10b981; border-radius: 18px; padding: 16px; margin-bottom: 16px; }}
.sec-box {{ background: rgba(19, 28, 49, 0.85); border: 1px solid #283857; border-radius: 12px; padding: 12px; margin-top: 10px; }}
.sec-title {{ font-size: 11px; font-weight: 800; letter-spacing: 0.8px; color: #94a3b8; text-transform: uppercase; margin-bottom: 8px; }}
.stButton > button {{ width: 100%; border-radius: 14px; font-weight: 800; font-size: 14px; padding: 11px 6px; }}
</style>
<div class="hero-wow">
  <div class="hero-badge">⚡ STADIUM ANALYTICS • EDIZIONE ELITE</div>
  <div class="hero-title">⚽ TITAN CALCIO PRO</div>
  <div class="hero-sub">11 Campionati & Coppe • Big Match • Infortuni • Formazioni 1h Prima • Verifica Vincite</div>
</div>
""", unsafe_allow_html=True)

if "menu" not in st.session_state: st.session_state.menu = "schedine"
if "storico_schedine" not in st.session_state: st.session_state.storico_schedine = dict()

m1, m2 = st.columns(2)
if m1.button("🏆 Schedine Pronte", type="primary" if st.session_state.menu=="schedine" else "secondary"): st.session_state.menu = "schedine"; st.rerun()
if m2.button("⏱️ Live 1h Prima (Giocatori)", type="primary" if st.session_state.menu=="live1h" else "secondary"): st.session_state.menu = "live1h"; st.rerun()
m3, m4 = st.columns(2)
if m3.button("🎯 Scegli Quota (2x - 20x)", type="primary" if st.session_state.menu=="target" else "secondary"): st.session_state.menu = "target"; st.rerun()
if m4.button("✅ Risultati & Vinte", type="primary" if st.session_state.menu=="vinte" else "secondary"): st.session_state.menu = "vinte"; st.rerun()
if st.button("📅 Tutte le Partite & Analisi Singola", type="primary" if st.session_state.menu=="palinsesto" else "secondary"): st.session_state.menu = "palinsesto"; st.rerun()
LEAGUE_IDS = {
    "🇮🇹 Serie A": 135,
    "🇮🇹 Coppa Italia": 137,
    "🏆 Champions League": 2,
    "🟠 Europa League": 3,
    "🟢 Conference League": 848,
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": 39,
    "🇪🇸 La Liga": 140,
    "🇩🇪 Bundesliga": 78,
    "🇫🇷 Ligue 1": 61,
    "🇮🇹 Serie B": 136,
    "🇳🇱 Eredivisie": 88
}
default_key = st.secrets.get("API_FOOTBALL_KEY", "") if hasattr(st, "secrets") else ""

with st.expander("⚙️ IMPOSTAZIONI & CALCOLO VINCITA (Tocca qui)", expanded=False):
    api_key = st.text_input("🔑 Chiave API-Football (per dati e titolari reali):", value=default_key, type="password")
    c_f1, c_f2 = st.columns(2)
    giorni_avanti = c_f1.selectbox("📅 Giorni in avanti:", (3, 7, 10), index=1)
    filtro_gg = c_f2.selectbox("🗓️ Quali giorni:", ("Tutti i Giorni", "Solo Weekend (Ven-Sab-Dom)", "Solo Infrasettimanale (Lun-Gio)"))
    c_f3, c_f4 = st.columns(2)
    puntata = c_f3.number_input("💶 Puntata (€):", 1.0, 5000.0, 10.0, 5.0)
    alta_fid = c_f4.toggle("🟢 Solo Giocate Facili (4-5 ⭐)", False)
    cerca_sq = st.text_input("🔍 Cerca squadra:", "")
    scelte = st.multiselect("🏆 Campionati & Coppe:", list(LEAGUE_IDS.keys()), default=list(LEAGUE_IDS.keys())[:9])
    if st.button("🔄 Aggiorna Dati e Risultati"): st.cache_data.clear(); st.rerun()

if not scelte: st.stop()
GIORNI_IT = ("Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom")
API_BASE = "https://api-sports.io"

@st.cache_data(ttl=900)
def fetch_live_fixtures(key, leghe_sel, gg):
    if not key: return list()
    headers = {"x-apisports-key": key}
    oggi = datetime.now()
    inizio, fine = oggi - timedelta(days=2), oggi + timedelta(days=gg)
    season = oggi.year if oggi.month >= 7 else oggi.year - 1
    out = list()
    for nome_lega in leghe_sel:
        lid = LEAGUE_IDS[nome_lega]
        try:
            r = requests.get(f"{API_BASE}/fixtures", headers=headers, params={"league": lid, "season": season, "from": inizio.strftime("%Y-%m-%d"), "to": fine.strftime("%Y-%m-%d")}, timeout=8).json()
            for f in r.get("response", list()):
                st_s = f["fixture"]["status"]["short"]
                if st_s in ("NS", "TBD", "1H", "HT", "2H", "FT", "AET", "PEN"):
                    out.append({"lega": nome_lega, "lid": lid, "season": season, "fid": f["fixture"]["id"], "status": st_s, "gh": f["goals"]["home"], "ga": f["goals"]["away"], "dt": f["fixture"]["date"], "h_id": f["teams"]["home"]["id"], "h_name": f["teams"]["home"]["name"], "a_id": f["teams"]["away"]["id"], "a_name": f["teams"]["away"]["name"]})
        except Exception: pass
    return out
@st.cache_data(ttl=600)
def fetch_official_lineup_and_inj(key, fid):
    if not key or not fid: return dict(), list()
    headers = {"x-apisports-key": key}
    res, inj = dict(), list()
    try:
        r = requests.get(f"{API_BASE}/fixtures/lineups", headers=headers, params={"fixture": fid}, timeout=8).json()
        for team_blk in r.get("response", list()):
            tid = team_blk["team"]["id"]
            res[tid] = [p["player"]["name"] for p in team_blk.get("startXI", list()) if p["player"].get("pos") in ("F", "M")]
    except Exception: pass
    try:
        ri = requests.get(f"{API_BASE}/injuries", headers=headers, params={"fixture": fid}, timeout=6).json()
        inj = [x["player"]["name"] for x in ri.get("response", list())[:4]]
    except Exception: pass
    return res, inj

@st.cache_data(ttl=3600)
def fetch_team_real(key, lid, season, tid):
    headers = {"x-apisports-key": key}
    gf, ga, form, players = 1.45, 1.25, "🟢🟡🟢🟡🟢", list()
    try:
        st_r = requests.get(f"{API_BASE}/teams/statistics", headers=headers, params={"league": lid, "season": season, "team": tid}, timeout=8).json()
        resp = st_r.get("response", dict())
        if resp:
            gf = float(resp["goals"]["for"]["average"]["total"] or 1.45)
            ga = float(resp["goals"]["against"]["average"]["total"] or 1.25)
            raw_f = (resp.get("form") or "WDWLW")[-5:]
            form = "".join(["🟢" if x=="W" else ("🟡" if x=="D" else "🔴") for x in raw_f])
    except Exception: pass
    try:
        pl_r = requests.get(f"{API_BASE}/players", headers=headers, params={"team": tid, "season": season}, timeout=8).json()
        cand = list()
        for p in pl_r.get("response", list()):
            stat = p["statistics"][0] if p.get("statistics") else dict()
            pos = stat.get("games", dict()).get("position", "")
            sot = stat.get("shots", dict()).get("on") or 0
            gls = stat.get("goals", dict()).get("total") or 0
            apps = max(stat.get("games", dict()).get("appearences") or 1, 1)
            if pos in ("Attacker", "Midfielder"): cand.append((p["player"]["name"], sot / apps, gls / apps))
        cand.sort(key=lambda x: (x[1], x[2]), reverse=True)
        players = cand[:5]
    except Exception: pass
    return gf, ga, form, players

def check_esito(cod_mercato, gh, ga, extra=""):
    if gh is None or ga is None: return "IN CORSO"
    tot = gh + ga
    if cod_mercato == "1X": return "PRESA" if gh >= ga else "PERSA"
    if cod_mercato == "1": return "PRESA" if gh > ga else "PERSA"
    if cod_mercato == "2": return "PRESA" if ga > gh else "PERSA"
    if cod_mercato == "X": return "PRESA" if gh == ga else "PERSA"
    if cod_mercato == "Over1.5": return "PRESA" if tot >= 2 else "PERSA"
    if cod_mercato == "Over2.5": return "PRESA" if tot >= 3 else "PERSA"
    if cod_mercato == "Over3.5": return "PRESA" if tot >= 4 else "PERSA"
    if cod_mercato == "Gol": return "PRESA" if (gh > 0 and ga > 0) else "PERSA"
    if cod_mercato == "MultiRis": return "PRESA" if f"{gh}-{ga}" in extra else "PERSA"
    return "DA GIOCARE"
def calc_match(fid, status, gh, ga, lega, dt_obj, h_name, a_name, h_gf, h_ga, a_gf, a_ga, h_form, a_form, h_pl, a_pl, lineups_dict, inj_list, h_id, a_id):
    xgc = round(min(max((h_gf * a_ga) / 1.25, 0.35), 3.10), 2)
    xgo = round(min(max((a_gf * h_ga) / 1.40, 0.25), 2.75), 2)
    mat = np.zeros((7, 7))
    for i in range(7):
        for j in range(7):
            mat[i, j] = poisson.pmf(i, xgc) * poisson.pmf(j, xgo)
    mat /= mat.sum()
    p1, px, p2 = np.tril(mat,-1).sum()*100, np.diag(mat).sum()*100, np.triu(mat,1).sum()*100
    rng = np.random.default_rng(42)
    sc, so = rng.poisson(xgc, 10000), rng.poisson(xgo, 10000)
    tot = sc + so
    ris_all = sorted([(f"{i}-{j}", mat[i,j]*100) for i in range(6) for j in range(6)], key=lambda x: x[1], reverse=True)
    ris_alti = sorted([(f"{i}-{j}", mat[i,j]*100) for i in range(6) for j in range(6) if (i+j)>=3], key=lambda x: x[1], reverse=True)
    cc, co = round(3.8 + xgc * 1.4, 1), round(3.2 + xgo * 1.3, 1)
    ctot = round(cc + co, 1)
    ov75_c, ov85_c, ov95_c, un95_c = round((1-poisson.cdf(7,ctot))*100), round((1-poisson.cdf(8,ctot))*100), round((1-poisson.cdf(9,ctot))*100), round(poisson.cdf(9,ctot)*100)
    if ov95_c >= 72: corner_pick, corner_prob = f"10+ Angoli • Over 9.5 ({ov95_c}%)", ov95_c
    elif ov85_c >= 72: corner_pick, corner_prob = f"9+ Angoli • Over 8.5 ({ov85_c}%)", ov85_c
    elif ov75_c >= 72: corner_pick, corner_prob = f"8+ Angoli • Over 7.5 ({ov75_c}%)", ov75_c
    else: corner_pick, corner_prob = f"Massimo 9 Angoli • Under 9.5 ({un95_c}%)", un95_c
    scarto = abs(h_gf - a_gf) + abs(h_ga - a_ga)
    bonus_coppa = 0.7 if any(w in lega for w in ("Coppa", "Champions", "Europa", "Conference")) else 0.0
    gt = round(min(max(5.5 - scarto * 0.95 + bonus_coppa, 2.8), 6.3), 1)
    ov35_k, ov45_k, un45_k = round((1-poisson.cdf(3,gt))*100), round((1-poisson.cdf(4,gt))*100), round(poisson.cdf(4,gt)*100)
    if ov45_k >= 67: card_pick = f"5+ Cartellini • Over 4.5 ({ov45_k}%)"
    elif ov35_k >= 70: card_pick = f"4+ Cartellini • Over 3.5 ({ov35_k}%)"
    else: card_pick = f"Massimo 4 Cartellini • Under 4.5 ({un45_k}%)"
    starters_h, starters_a = lineups_dict.get(h_id, list()), lineups_dict.get(a_id, list())
    lineup_ufficiale = bool(starters_h and starters_a)
    if lineup_ufficiale:
        h_filt = [p for p in h_pl if any(p[0].split()[-1] in s for s in starters_h)] or [(s, 1.1, 0.35) for s in starters_h[:3]]
        a_filt = [p for p in a_pl if any(p[0].split()[-1] in s for s in starters_a)] or [(s, 1.0, 0.30) for s in starters_a[:3]]
    else:
        h_filt = list(h_pl) if h_pl else [(f"Punta {h_name}", 1.2, 0.40), (f"Ala {h_name}", 0.9, 0.28)]
        a_filt = list(a_pl) if a_pl else [(f"Punta {a_name}", 1.1, 0.35), (f"Ala {a_name}", 0.8, 0.25)]
    while len(h_filt) < 2: h_filt.append((f"Titolare {h_name}", 0.9, 0.25))
    while len(a_filt) < 2: a_filt.append((f"Titolare {a_name}", 0.8, 0.22))
    hp = [(n, min(89, int(52 + sot*24)), min(64, int(18 + gls*55))) for n, sot, gls in h_filt[:2]]
    ap = [(n, min(86, int(50 + sot*24)), min(58, int(16 + gls*55))) for n, sot, gls in a_filt[:2]]
    best_sot_name, best_sot_p = (hp[0][0], hp[0][1]) if hp[0][1] >= ap[0][1] else (ap[0][0], ap[0][1])
    best_goal_name, best_goal_p = (hp[0][0], hp[0][2]) if hp[0][2] >= ap[0][2] else (ap[0][0], ap[0][2])
    poss_c = min(max(int(round((h_gf / max(h_gf + a_gf, 0.5)) * 100)), 35), 68)
    att_pct = min(max(int(round((xgc / max(xgc + xgo, 0.5)) * 100)), 25), 80)
    o05_1t = min(92.0, (1 - np.exp(-(xgc+xgo)*0.45))*100)
    mp = max(p1, p2, p1+px, p2+px)
    st_f = "⭐⭐⭐⭐⭐" if mp>75 else ("⭐⭐⭐⭐" if mp>67 else "⭐⭐⭐")
    data_ora = f"{GIORNI_IT[dt_obj.weekday()]} {dt_obj.strftime('%d/%m • %H:%M')}"
    ora_form = (dt_obj - timedelta(minutes=60)).strftime('%H:%M')
    finita = status in ("FT", "AET", "PEN")
    ris_reale = f"{gh}-{ga}" if (gh is not None and ga is not None) else ""
    inj_str = ", ".join(inj_list) if inj_list else "Nessun big assente segnalato"
    return {"fid":fid,"status":status,"finita":finita,"gh":gh,"ga":ga,"ris_reale":ris_reale,"lineup_ok":lineup_ufficiale,"ora_form":ora_form,"inj":inj_str,"DataOra":data_ora,"SortDt":dt_obj.strftime('%Y-%m-%d %H:%M'),"Lega":lega,"Match":f"{h_name} vs {a_name}","h_name":h_name,"a_name":a_name,"p1":p1,"px":px,"p2":p2,"1X":p1+px,"X2":p2+px,"Gol":np.mean((sc>0)&(so>0))*100,"Over1.5":np.mean(tot>=2)*100,"Over2.5":np.mean(tot>=3)*100,"Over3.5":np.mean(tot>=4)*100,"O05_1T":o05_1t,"PF11":p1*0.62,"MG24":np.mean((tot>=2)&(tot<=4))*100,"C1XO15":np.mean((sc>=so)&(tot>=2))*100,"ris":ris_all[:6],"ris_alti":ris_alti[:3],"ctot":ctot,"cc":cc,"co":co,"ov75c":ov75_c,"ov85c":ov85_c,"ov95c":ov95_c,"un95c":un95_c,"cpick":corner_pick,"cprob":corner_prob,"gt":gt,"kpick":card_pick,"hp":hp,"ap":ap,"sot_name":best_sot_name,"sot_prob":best_sot_p,"goal_name":best_goal_name,"goal_prob":best_goal_p,"combo_1x_sot":round((p1+px)*best_sot_p/100,1),"combo_o15_goal":round(np.mean(tot>=2)*best_goal_p,1),"poss_c":poss_c,"poss_o":100-poss_c,"att_pct":att_pct,"stelle":st_f,"q1":round(100/max(p1,5),2),"qx":round(100/max(px,5),2),"q2":round(100/max(p2,5),2),"xgc":xgc,"xgo":xgo,"fc":h_form,"fo":a_form}
live_list = fetch_live_fixtures(api_key, scelte, giorni_avanti)
partite = list()
now_utc = datetime.now(timezone.utc)
if live_list:
    for fx in live_list[:55]:
        dt_o = datetime.fromisoformat(fx["dt"].replace("Z", "+00:00"))
        wd = dt_o.weekday()
        if filtro_gg == "Solo Weekend (Ven-Sab-Dom)" and wd < 4: continue
        if filtro_gg == "Solo Infrasettimanale (Lun-Gio)" and wd >= 4: continue
        mins_to_ko = (dt_o - now_utc).total_seconds() / 60.0
        lu, inj = fetch_official_lineup_and_inj(api_key, fx["fid"]) if (-30 <= mins_to_ko <= 75) else (dict(), list())
        hgf, hga, hf, hpl = fetch_team_real(api_key, fx["lid"], fx["season"], fx["h_id"])
        agf, aga, af, apl = fetch_team_real(api_key, fx["lid"], fx["season"], fx["a_id"])
        partite.append(calc_match(fx["fid"], fx["status"], fx["gh"], fx["ga"], fx["lega"], dt_o, fx["h_name"], fx["a_name"], hgf, hga, agf, aga, hf, af, hpl, apl, lu, inj, fx["h_id"], fx["a_id"]))
else:
    DEMO = (
        ("🇮🇹 Serie A","FT",2,1,"Inter","Juventus",2.3,0.7,1.4,1.2,"🟢🟢🟡🟢🟢","🟡🟢🟢🟢🟡",(("Lautaro",1.6,0.55),("Thuram",1.4,0.48)),(("David",1.4,0.46),("Yildiz",1.2,0.35)),True),
        ("🇮🇹 Coppa Italia","NS",None,None,"Napoli","Lazio",1.9,0.8,1.8,1.1,"🟢🟢🟢🔴🟢","🟢🟢🔴🟢🟢",(("Hojlund",1.5,0.50),("McTominay",1.1,0.32)),(("Castellanos",1.4,0.45),("Zaccagni",1.2,0.38)),False),
        ("🏆 Champions League","NS",None,None,"Barcelona","Real Madrid",2.4,1.0,2.3,0.9,"🟢🟢🟢🔴🟢","🟢🟢🔴🟢🟢",(("Yamal",1.7,0.54),("Raphinha",1.5,0.48)),(("Mbappe",1.8,0.62),("Vinicius",1.6,0.52)),True),
        ("🟠 Europa League","NS",None,None,"Roma","Athletic Bilbao",1.7,1.0,1.7,1.0,"🔴🟡🟢🟢🟢","🟢🟡🟢🟢🟡",(("Dovbyk",1.5,0.48),("Dybala",1.2,0.36)),(("N. Williams",1.4,0.42),("Sancet",1.2,0.38)),False),
        ("🟢 Conference League","NS",None,None,"Fiorentina","Chelsea",1.5,1.2,2.4,0.7,"🟢🟢🟢🟡🔴","🟢🟡🟢🟢🔴",(("Kean",1.5,0.50),("Gudmundsson",1.2,0.38)),(("Palmer",1.7,0.56),("Jackson",1.4,0.44)),False)
    )
    for idx_d, d in enumerate(DEMO):
        dt_o = datetime.now() + timedelta(minutes=-180 if d[1]=="FT" else (45 if d[14] else 300+idx_d*120))
        lu_demo = {1:("Lautaro","Thuram","Yamal","Raphinha"), 2:("David","Yildiz","Mbappe","Vinicius")} if d[14] else dict()
        partite.append(calc_match(idx_d, d[1], d[2], d[3], d[0], dt_o, d[4], d[5], d[6], d[7], d[8], d[9], d[10], d[11], d[12], d[13], lu_demo, list(), 1, 2))

df = pd.DataFrame(partite)
if cerca_sq.strip() and not df.empty: df = df[df["Match"].str.contains(cerca_sq.strip(), case=False, na=False)]
if df.empty: st.warning("Nessuna partita trovata."); st.stop()
if alta_fid: df = df[df["stelle"].isin(("⭐⭐⭐⭐","⭐⭐⭐⭐⭐"))]
df_future = df[df["finita"] == False] if not df[df["finita"] == False].empty else df

top_m = df_future.sort_values("1X", ascending=False).iloc[0]
st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card"><div style="font-size:10px; color:#94a3b8; font-weight:800;">PARTITE ATTIVE</div><div style="font-size:20px; font-weight:900; color:#10b981;">{len(df)}</div></div>
  <div class="kpi-card"><div style="font-size:10px; color:#94a3b8; font-weight:800;">TOP SICUREZZA</div><div style="font-size:20px; font-weight:900; color:#fbbf24;">{df_future['1X'].max():.0f}%</div></div>
  <div class="kpi-card"><div style="font-size:10px; color:#94a3b8; font-weight:800;">TITOLARI 1H</div><div style="font-size:20px; font-weight:900; color:#60a5fa;">{int(df['lineup_ok'].sum())}</div></div>
</div>
<div style="background:linear-gradient(90deg,#1e293b,#0f172a); border:1.5px solid #fbbf24; border-radius:14px; padding:12px 14px; margin-bottom:14px;">
  <div style="font-size:11px; color:#fbbf24; font-weight:900;">🔥 PARTITA PIÙ SICURA DEL MOMENTO</div>
  <div style="font-size:17px; font-weight:900; color:#fff;">{top_m['Match']} <span style="font-size:12px; color:#94a3b8;">({top_m['Lega']})</span></div>
  <div style="font-size:12px; color:#34d399; font-weight:700;">🕒 {top_m['DataOra']} ➡️ 1X ({top_m['1X']:.0f}%) • {top_m['cpick']}</div>
</div>
""", unsafe_allow_html=True)
def render_card(r, lbl, prob_val, show_players=False, esito_stato=""):
    b1 = "border:2px solid #10b981; background:rgba(16,185,129,0.22);" if r['p1']>=max(r['px'],r['p2']) else "border:1px solid #334155; background:#0b1120;"
    bx = "border:2px solid #10b981; background:rgba(16,185,129,0.22);" if r['px']>max(r['p1'],r['p2']) else "border:1px solid #334155; background:#0b1120;"
    b2 = "border:2px solid #10b981; background:rgba(16,185,129,0.22);" if r['p2']>max(r['p1'],r['px']) else "border:1px solid #334155; background:#0b1120;"
    diff_badge = "🔥 TOP" if prob_val >= 82 else ("🟢 FACILE" if prob_val >= 72 else ("🟡 MEDIA" if prob_val >= 54 else "🔴 ALTA"))
    stato_form = "🟢 FORMAZIONI UFFICIALI CONFERMATE" if r['lineup_ok'] else f"⏳ Formazioni ufficiali alle {r['ora_form']}"
    card_cls = "card-win" if esito_stato == "PRESA" else "card-pro"
    esito_banner = f"""<div style="background:#10b981; color:#022c22; padding:8px; border-radius:8px; font-weight:900; font-size:15px; text-align:center; margin-bottom:8px;">🎉 PRONOSTICO VINCENTE! (FINALE: {r['ris_reale']})</div>""" if esito_stato=="PRESA" else (f"""<div style="background:#ef4444; color:#fff; padding:8px; border-radius:8px; font-weight:900; font-size:14px; text-align:center; margin-bottom:8px;">❌ NON PRESA (FINALE: {r['ris_reale']})</div>""" if esito_stato=="PERSA" else "")
    player_html = f"""<div class="sec-box" style="border-color:#d97706;"><div class="sec-title" style="color:#fbbf24;">🎯 GIOCATORI TITOLARI CONFERMATI</div><div style="font-size:13px; color:#fde68a; line-height:1.7;"><b>{r['h_name']}:</b> {r['hp'][0][0]} almeno 1 tiro in porta ({r['hp'][0][1]}%) • {r['hp'][1][0]} ({r['hp'][1][1]}%)<br><b>{r['a_name']}:</b> {r['ap'][0][0]} almeno 1 tiro in porta ({r['ap'][0][1]}%) • {r['ap'][1][0]} ({r['ap'][1][1]}%)<br>⚽ <b>Marcatore Titolare Top:</b> {r['goal_name']} ({r['goal_prob']}%)<br>🚑 <b>Indisponibili:</b> {r['inj']}</div></div>""" if show_players else ""
    r0, r1, r2 = r['ris'][0][0], r['ris'][1][0], r['ris'][2][0]
    ra0, ra1, ra2 = r['ris_alti'][0][0], r['ris_alti'][1][0], r['ris_alti'][2][0]
    st.markdown(f"""
    <div class="{card_cls}">
      {esito_banner}
      <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px; color:#94a3b8; font-weight:700; gap:4px;">
        <span>{r['Lega']}</span>
        <span style="background:linear-gradient(90deg,#f59e0b,#fbbf24); color:#000; padding:3px 8px; border-radius:6px; font-weight:900; white-space:nowrap;">🕒 {r['DataOra']}</span>
        <span style="white-space:nowrap;">{diff_badge}</span>
      </div>
      <div style="font-size:21px; font-weight:900; color:#ffffff; margin:8px 0 2px 0;">{r['Match']}</div>
      <div style="font-size:12px; color:#34d399; font-weight:700; margin-bottom:8px;">{stato_form}</div>
      <div style="background:linear-gradient(90deg,#10b981,#34d399); color:#022c22; padding:10px 12px; border-radius:10px; font-weight:900; font-size:15px; text-align:center; margin-bottom:10px;">✅ COSA GIOCARE: {lbl}</div>
      <div class="sec-box">
        <div class="sec-title">⚔️ CONFRONTO DIRETTO (CASA vs OSPITE)</div>
        <div style="font-size:12px; color:#cbd5e1; margin-bottom:6px;">Forma: {r['fc']} &nbsp;vs&nbsp; {r['fo']}</div>
        <div style="font-size:11px; color:#94a3b8; display:flex; justify-content:space-between;"><span>Gol Previsti ({r['xgc']})</span><span>({r['xgo']})</span></div>
        <div style="display:flex; height:7px; border-radius:5px; overflow:hidden; margin:3px 0 7px 0;"><div style="width:{r['att_pct']}%; background:#10b981;"></div><div style="width:{100-r['att_pct']}%; background:#3b82f6;"></div></div>
        <div style="font-size:11px; color:#94a3b8; display:flex; justify-content:space-between;"><span>Possesso Palla ({r['poss_c']}%)</span><span>({r['poss_o']}%)</span></div>
        <div style="display:flex; height:7px; border-radius:5px; overflow:hidden; margin-top:3px;"><div style="width:{r['poss_c']}%; background:#10b981;"></div><div style="width:{r['poss_o']}%; background:#3b82f6;"></div></div>
      </div>
      <div class="sec-box">
        <div class="sec-title">📊 ESITO FINALE (1 = CASA • X = PARI • 2 = OSPITE)</div>
        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:6px;">
          <div style="{b1} border-radius:8px; padding:8px 4px; text-align:center;"><div style="font-size:11px; color:#94a3b8; font-weight:800;">1 CASA</div><div style="font-size:19px; font-weight:900; color:#fff;">{r['p1']:.0f}%</div><div style="font-size:12px; color:#34d399;">q.{r['q1']}</div></div>
          <div style="{bx} border-radius:8px; padding:8px 4px; text-align:center;"><div style="font-size:11px; color:#94a3b8; font-weight:800;">X PARI</div><div style="font-size:19px; font-weight:900; color:#fff;">{r['px']:.0f}%</div><div style="font-size:12px; color:#cbd5e1;">q.{r['qx']}</div></div>
          <div style="{b2} border-radius:8px; padding:8px 4px; text-align:center;"><div style="font-size:11px; color:#94a3b8; font-weight:800;">2 OSPITE</div><div style="font-size:19px; font-weight:900; color:#fff;">{r['p2']:.0f}%</div><div style="font-size:12px; color:#60a5fa;">q.{r['q2']}</div></div>
        </div>
      </div>
      <div class="sec-box" style="border-color:#2563eb;">
        <div class="sec-title" style="color:#93c5fd;">📐 CALCI D'ANGOLO (MEDIA: {r['ctot']} TOTALI)</div>
        <div style="font-size:14px; font-weight:900; color:#60a5fa; margin-bottom:6px;">👉 PIÙ SICURO: {r['cpick']}</div>
        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:6px; text-align:center; font-size:11px;">
          <div style="background:#0b1120; padding:6px 4px; border-radius:6px;">8+ Angoli<br><b style="font-size:15px; color:#34d399;">{r['ov75c']}%</b></div>
          <div style="background:#0b1120; padding:6px 4px; border-radius:6px;">9+ Angoli<br><b style="font-size:15px; color:#fff;">{r['ov85c']}%</b></div>
          <div style="background:#0b1120; padding:6px 4px; border-radius:6px;">10+ Angoli<br><b style="font-size:15px; color:#fff;">{r['ov95c']}%</b></div>
        </div>
      </div>
      <div class="sec-box">
        <div class="sec-title">⚽ GOL, CARTELLINI & RISULTATI ESATTI</div>
        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:6px; text-align:center; font-size:11px; margin-bottom:8px;">
          <div style="background:#0b1120; padding:6px 4px; border-radius:6px;">2+ Gol<br><b style="font-size:15px; color:#34d399;">{r['Over1.5']:.0f}%</b></div>
          <div style="background:#0b1120; padding:6px 4px; border-radius:6px;">3+ Gol<br><b style="font-size:15px; color:#34d399;">{r['Over2.5']:.0f}%</b></div>
          <div style="background:#0b1120; padding:6px 4px; border-radius:6px;">Gol / Gol<br><b style="font-size:15px; color:#34d399;">{r['Gol']:.0f}%</b></div>
        </div>
        <div style="font-size:13px; color:#e2e8f0; line-height:1.6;">🟨 <b>Cartellini:</b> {r['kpick']}<br>🔢 <b>Risultati Classici:</b> {r0} / {r1} / {r2}<br>🔥 <b>Se Goleada (3+ Gol):</b> {ra0} / {ra1} / {ra2}</div>
      </div>
      {player_html}
    </div>""", unsafe_allow_html=True)
schedine_def = (
    ("🟢 1. Schedina Facile: Casa Vince o Pareggia (1X)", "Vinci se la squadra di casa NON perde (vince o pareggia).", df_future.sort_values("1X", ascending=False).head(6), lambda r: ("1X", r['1X'], f"Vince {r['h_name']} o Pareggio • 1X ({r['1X']:.0f}%)", "")),
    ("🟢 2. Schedina Facile: Almeno 2 Gol Totali (Over 1.5)", "Vinci se nella partita vengono segnati almeno 2 gol in totale.", df_future.sort_values("Over1.5", ascending=False).head(6), lambda r: ("Over1.5", r['Over1.5'], f"Almeno 2 Gol nella partita • Over 1.5 ({r['Over1.5']:.0f}%)", "")),
    ("🟡 3. Vittorie Secche: Chi Vince (1 oppure 2)", "Vinci se la squadra favorita vince la partita.", df_future.assign(m=df_future.loc[:, ("p1","p2")].max(axis=1)).sort_values("m", ascending=False).head(6), lambda r: ("1" if r['p1']>r['p2'] else "2", max(r['p1'],r['p2']), f"Vince {r['h_name'] if r['p1']>r['p2'] else r['a_name']} • Esito {'1' if r['p1']>r['p2'] else '2'} ({max(r['p1'],r['p2']):.0f}%)", "")),
    ("🟢 4. Gol già nel Primo Tempo (Over 0.5 1°T)", "Vinci se viene segnato almeno 1 gol nei primi 45 minuti.", df_future.sort_values("O05_1T", ascending=False).head(6), lambda r: ("Over1.5", r['O05_1T'], f"Almeno 1 Gol nel 1° Tempo • Over 0.5 1°T ({r['O05_1T']:.0f}%)", "")),
    ("🟡 5. Partite con Tanti Gol: Almeno 3 Gol (Over 2.5)", "Vinci se nella partita ci sono almeno 3 gol totali (es. 2-1, 3-0).", df_future.sort_values("Over2.5", ascending=False).head(6), lambda r: ("Over2.5", r['Over2.5'], f"Almeno 3 Gol nella partita • Over 2.5 ({r['Over2.5']:.0f}%)", "")),
    ("🟡 6. Segnano Entrambe le Squadre (Gol / Gol)", "Vinci se sia Casa che Ospite fanno almeno 1 gol.", df_future.sort_values("Gol", ascending=False).head(6), lambda r: ("Gol", r['Gol'], f"Segnano Entrambe le Squadre • GOL ({r['Gol']:.0f}%)", "")),
    ("🟢 7. Calci d'Angolo Sicuri (8+ / 9+ Corner)", "Vinci se le due squadre superano la soglia sicura di calci d'angolo.", df_future.sort_values("cprob", ascending=False).head(6), lambda r: ("Over1.5", r['cprob'], r['cpick'], "")),
    ("🟡 8. Pochi Calci d'Angolo (Massimo 9 • Under 9.5)", "Vinci se ci sono al massimo 9 calci d'angolo in tutta la partita.", df_future.sort_values("un95c", ascending=False).head(5), lambda r: ("Over1.5", r['un95c'], f"Massimo 9 Calci d'Angolo • Under 9.5 ({r['un95c']}%)", "")),
    ("🔴 9. Partite Pazze con Almeno 4 Gol (Over 3.5)", "Schedina più rischiosa con quota alta: servono almeno 4 gol.", df_future.sort_values("Over3.5", ascending=False).head(5), lambda r: ("Over3.5", r['Over3.5'], f"Almeno 4 Gol nella partita • Over 3.5 ({r['Over3.5']:.0f}%)", "")),
    ("🔴 10. Multi-Risultati Esatti Classici", "Vinci se la partita finisce con uno dei 3 risultati indicati.", df_future.sort_values("1X", ascending=False).head(4), lambda r: ("MultiRis", 48.0, f"Risultato Esatto tra: {r['ris'][0][0]} / {r['ris'][1][0]} / {r['ris'][2][0]}", f"{r['ris'][0][0]},{r['ris'][1][0]},{r['ris'][2][0]}")),
    ("🔴 11. Multi-Risultati Goleada (3-1, 4-1, 4-2)", "Vinci se esce uno dei 3 risultati con tanti gol indicati.", df_future.sort_values("Over3.5", ascending=False).head(4), lambda r: ("MultiRis", 36.0, f"Risultato Alto tra: {r['ris_alti'][0][0]} / {r['ris_alti'][1][0]} / {r['ris_alti'][2][0]}", f"{r['ris_alti'][0][0]},{r['ris_alti'][1][0]},{r['ris_alti'][2][0]}")),
    ("🔴 12. Sistema Pareggi (Esito X)", "Schedina ad alta quota: vinci se le partite finiscono in pareggio.", df_future.sort_values("px", ascending=False).head(5), lambda r: ("X", r['px'], f"Finisce in Pareggio • X ({r['px']:.0f}%)", ""))
)

for tit, spieg, ds, fn in schedine_def:
    if tit not in st.session_state.storico_schedine:
        evs, qt = list(), 1.0
        for _, r in ds.iterrows():
            cod, prv, lbl, ext = fn(r)
            qt *= (100.0 / max(prv, 10.0))
            evs.append({"fid": r["fid"], "Match": r["Match"], "DataOra": r["DataOra"], "Lega": r["Lega"], "cod": cod, "lbl": lbl, "ext": ext, "prob": prv})
        st.session_state.storico_schedine[tit] = {"quota": round(qt, 2), "eventi": evs}

if st.session_state.menu == "schedine":
    st.subheader("🏆 Schedine Pronte (Campionati & Coppe)")
    for idx, (tit, spieg, ds, fn) in enumerate(schedine_def):
        with st.expander(tit, expanded=(idx < 2)):
            st.info(f"💡 **Come funziona:** {spieg}")
            q_tot, testo_wa = 1.0, [f"⚽ *{tit}*"]
            for _, r in ds.iterrows():
                cod, pr_v, lbl, ext = fn(r)
                q_tot *= (100.0 / max(pr_v, 10.0))
                testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {lbl}")
                st_esito = check_esito(cod, r['gh'], r['ga'], ext) if r['finita'] else ""
                render_card(r, lbl, pr_v, show_players=False, esito_stato=st_esito)
            st.success(f"💰 Quota Totale Stimata: **{q_tot:.2f}** | Con **{puntata:.0f}€** vinci circa **{round(puntata*q_tot,2):.2f}€**")
            st.code("\n".join(testo_wa), language="text")

elif st.session_state.menu == "target":
    st.subheader("🎯 Scegli Quanto Vuoi Vincere (Generatore Automatico)")
    target_q = st.select_slider("Scegli il moltiplicatore obiettivo:", options=(2.0, 3.0, 5.0, 10.0, 20.0), value=3.0, format_func=lambda x: f"{x:.0f}x (Vinci {x*puntata:.0f}€ con {puntata:.0f}€)")
    q_acc, testo_wa = 1.0, [f"🎯 *Schedina Obiettivo {target_q:.0f}x*"]
    for _, r in df_future.sort_values("1X", ascending=False).iterrows():
        if q_acc >= target_q: break
        mk_l, pr_v = (f"Vince {r['h_name']} o Pareggio • 1X ({r['1X']:.0f}%)", r["1X"]) if r["1X"]>=74 else (f"Almeno 2 Gol • Over 1.5 ({r['Over1.5']:.0f}%)", r["Over1.5"])
        q_acc *= (100.0 / max(pr_v, 10.0))
        testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {mk_l}")
        render_card(r, mk_l, pr_v, show_players=False)
    st.success(f"💰 Quota Raggiunta: **{q_acc:.2f}x** | Con **{puntata:.0f}€** vinci circa **{round(puntata*q_acc,2):.2f}€**")
    st.code("\n".join(testo_wa), language="text")
elif st.session_state.menu == "live1h":
    st.subheader("⏱️ Schedine Giocatori & Combo (Solo Formazioni Ufficiali 1h Prima)")
    df_live = df[df["lineup_ok"] == True]
    if df_live.empty:
        st.warning("⏳ **Nessuna partita ha ancora le formazioni ufficiali.** Si sbloccano automaticamente **1 ora prima del calcio d'inizio**!")
        for _, r in df_future.sort_values("SortDt").head(6).iterrows():
            st.write(f"• **{r['Match']}** ({r['Lega']}) — Inizio: **{r['DataOra']}** ➡️ Formazioni alle **{r['ora_form']}**")
    else:
        st.success(f"🟢 **{len(df_live)} partite hanno l'11 titolare ufficiale confermato!**")
        sched_gioc = (
            ("🎯 1. Tiratori in Porta Titolari", "Vinci se il giocatore titolare fa almeno 1 tiro nello specchio.", df_live.sort_values("sot_prob", ascending=False), lambda r: (r['sot_prob'], f"{r['sot_name']} almeno 1 Tiro in Porta ({r['sot_prob']}%)")),
            ("⚽ 2. Marcatori Titolari", "Vinci se il giocatore titolare segna almeno 1 gol.", df_live.sort_values("goal_prob", ascending=False), lambda r: (r['goal_prob'], f"{r['goal_name']} Segna un Gol ({r['goal_prob']}%)")),
            ("🔥 3. Combo Esito + Tiratore Titolare", "Vinci se Casa non perde E il titolare fa 1 tiro in porta.", df_live.sort_values("combo_1x_sot", ascending=False), lambda r: (r['combo_1x_sot'], f"1X + {r['sot_name']} 1 Tiro in Porta ({r['combo_1x_sot']}%)")),
            ("💥 4. Super Combo Gol + Marcatore Titolare", "Vinci se ci sono almeno 2 gol E il titolare segna.", df_live.sort_values("combo_o15_goal", ascending=False), lambda r: (r['combo_o15_goal'], f"Almeno 2 Gol + {r['goal_name']} Segna ({r['combo_o15_goal']}%)"))
        )
        for tit, spieg, ds, fn in sched_gioc:
            with st.expander(tit, expanded=True):
                st.info(f"💡 **Come funziona:** {spieg}")
                q_tot, testo_wa = 1.0, [f"⏱️ *{tit}*"]
                for _, r in ds.iterrows():
                    pr_v, lbl = fn(r)
                    q_tot *= (100.0 / max(pr_v, 10.0))
                    testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {lbl}")
                    render_card(r, lbl, pr_v, show_players=True)
                st.success(f"💰 Quota Totale Stimata: **{q_tot:.2f}** | Con **{puntata:.0f}€** vinci circa **{round(puntata*q_tot,2):.2f}€**")
                st.code("\n".join(testo_wa), language="text")

elif st.session_state.menu == "vinte":
    st.subheader("✅ Verifica Risultati & Schedine Vincenti")
    df_finiti = df[df["finita"] == True]
    res_map = {r["Match"]: (r["gh"], r["ga"], r["ris_reale"]) for _, r in df_finiti.iterrows()}
    vinte_cnt, perse_cnt, in_corso_cnt = 0, 0, 0
    report_cards = list()
    for tit, info in st.session_state.storico_schedine.items():
        stati, dettagli = list(), list()
        for ev in info["eventi"]:
            if ev["Match"] in res_map:
                gh, ga, ris_s = res_map[ev["Match"]]
                es = check_esito(ev["cod"], gh, ga, ev["ext"])
                stati.append(es); dettagli.append((ev, es, ris_s))
            else:
                stati.append("ATTESA"); dettagli.append((ev, "ATTESA", ""))
        if all(s == "PRESA" for s in stati) and len(stati) > 0: vinte_cnt += 1; stato_sch = "VINCENTE"
        elif any(s == "PERSA" for s in stati): perse_cnt += 1; stato_sch = "PERSA"
        else: in_corso_cnt += 1; stato_sch = "ATTESA"
        report_cards.append((tit, info["quota"], stato_sch, dettagli))
    c_v1, c_v2, c_v3 = st.columns(3)
    c_v1.metric("🏆 Vincenti", f"{vinte_cnt}")
    c_v2.metric("❌ Non Prese", f"{perse_cnt}")
    c_v3.metric("⏳ In Attesa", f"{in_corso_cnt}")
    for tit, qt, st_sch, dett in report_cards:
        badge_tit = f"🏆 VINCENTE! • {tit}" if st_sch=="VINCENTE" else (f"❌ NON PRESA • {tit}" if st_sch=="PERSA" else f"⏳ IN ATTESA • {tit}")
        with st.expander(badge_tit, expanded=(st_sch=="VINCENTE")):
            if st_sch == "VINCENTE": st.success(f"🎉 **SCHEDINA VINCENTE!** Quota: **{qt:.2f}** • Vincita stimata: **{round(puntata*qt,2):.2f}€**")
            for ev, es, ris_s in dett:
                if es == "PRESA": st.markdown(f"✅ **PRESA** ({ris_s}) — {ev['Match']} ➡️ `{ev['lbl']}`")
                elif es == "PERSA": st.markdown(f"❌ **PERSA** ({ris_s}) — {ev['Match']} ➡️ `{ev['lbl']}`")
                else: st.markdown(f"⏳ **In attesa** ({ev['DataOra']}) — {ev['Match']} ➡️ `{ev['lbl']}`")

elif st.session_state.menu == "palinsesto":
    st.subheader("📅 Analisi Singola Partita & Palinsesto")
    match_sel = st.selectbox("🔍 Scegli una partita per l'analisi completa:", df["Match"].tolist())
    r_sel = df[df["Match"] == match_sel].iloc[0]
    render_card(r_sel, f"Consigliato: 1X ({r_sel['1X']:.0f}%)" if r_sel['1X']>=r_sel['X2'] else f"X2 ({r_sel['X2']:.0f}%)", max(r_sel['1X'], r_sel['X2']), show_players=True)
    df_ord = df.sort_values("SortDt")
    st.dataframe(df_ord.loc[:, ("DataOra", "Lega", "Match", "1X", "px", "Over2.5", "cpick", "kpick")].rename(columns={"DataOra":"Giorno e Ora","1X":"Casa Non Perde %","px":"Pareggio %","Over2.5":"Almeno 3 Gol %","cpick":"Angoli Sicuri","kpick":"Cartellini Sicuri"}), use_container_width=True)

st.markdown("<div style='text-align:center; font-size:11px; color:#64748b; margin-top:24px;'>ℹ️ Strumento ad uso esclusivamente statistico e informativo (18+). Le probabilità matematiche non garantiscono vincite.</div>", unsafe_allow_html=True)
