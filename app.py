import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import poisson
import requests
import io
from datetime import datetime, timedelta, timezone

st.set_page_config(page_title="AI Calcio Ultra Pro - Live Lineups", page_icon="⚽", layout="centered")

st.title("⚽ AI Calcio Ultra Pro • Live Lineups")
st.caption("10 Schedine Settimanali + 10 Schedine Pre-Match (60 min prima con Formazioni Ufficiali)")

with st.sidebar:
    st.header("⚙️ Configurazione Live")
    api_key = st.text_input("API-Football Key (per formazioni ufficiali 1h prima)", type="password", help="Registrati gratis su api-football.com per scaricare gli 11 titolari ufficiali.")
    st.info("Senza API Key l'app usa i dati statistici standard. Con API Key attiva il controllo titolari reali 60 minuti prima del fischio d'inizio.")

STATS_URLS = {
    "Serie A (Italia)": ["https://football-data.co.uk", "https://football-data.co.uk"],
    "Serie B (Italia)": ["https://football-data.co.uk", "https://football-data.co.uk"],
    "Premier League (Inghilterra)": ["https://football-data.co.uk", "https://football-data.co.uk"],
    "La Liga (Spagna)": ["https://football-data.co.uk", "https://football-data.co.uk"],
    "Bundesliga (Germania)": ["https://football-data.co.uk", "https://football-data.co.uk"],
    "Ligue 1 (Francia)": ["https://football-data.co.uk", "https://football-data.co.uk"]
}

LEAGUE_IDS_APIFOOTBALL = {
    "Serie A (Italia)": 135,
    "Serie B (Italia)": 136,
    "Premier League (Inghilterra)": 39,
    "La Liga (Spagna)": 140,
    "Bundesliga (Germania)": 78,
    "Ligue 1 (Francia)": 61
}

FIXTURE_URLS = {
    "Serie A (Italia)": "https://fixturedownload.com",
    "Premier League (Inghilterra)": "https://fixturedownload.com",
    "La Liga (Spagna)": "https://fixturedownload.com",
    "Bundesliga (Germania)": "https://fixturedownload.com",
    "Ligue 1 (Francia)": "https://fixturedownload.com"
}

ALIAS_SQUADRE = {
    "Inter Milan": "Inter", "AC Milan": "Milan", "AS Roma": "Roma",
    "Hellas Verona": "Verona", "Man Utd": "Man United", "Man City": "Man City",
    "Nott'm Forest": "Nott'm Forest", "Nottingham Forest": "Nott'm Forest",
    "Newcastle Utd": "Newcastle", "Spurs": "Tottenham", "Tottenham Hotspur": "Tottenham",
    "West Ham Utd": "West Ham", "Wolves": "Wolves", "Wolverhampton Wanderers": "Wolves",
    "Brighton & Hove Albion": "Brighton", "Leicester City": "Leicester",
    "Atletico Madrid": "Ath Madrid", "Athletic Club": "Ath Bilbao",
    "Real Betis": "Betis", "Real Sociedad": "Sociedad", "Celta Vigo": "Celta",
    "Bayern Munich": "Bayern Munich", "Bayer Leverkusen": "Leverkusen",
    "Borussia Dortmund": "Dortmund", "RB Leipzig": "RB Leipzig",
    "Paris Saint-Germain": "Paris SG", "PSG": "Paris SG", "Olympique Marseille": "Marseille",
    "Olympique Lyon": "Lyon", "AS Monaco": "Monaco"
}

def normalizza_nome(nome, elenco_valido):
    if nome in elenco_valido:
        return nome
    if nome in ALIAS_SQUADRE and ALIAS_SQUADRE[nome] in elenco_valido:
        return ALIAS_SQUADRE[nome]
    for valido in elenco_valido:
        if valido.lower() in nome.lower() or nome.lower() in valido.lower():
            return valido
    return None

@st.cache_data(ttl=3600)
def carica_statistiche(lega):
    for url in STATS_URLS[lega]:
        try:
            r = requests.get(url, timeout=10)
            if r.status_code == 200 and len(r.text) > 200:
                df = pd.read_csv(io.StringIO(r.text))
                base = ['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG']
                extra = [c for c in ['HC', 'AC', 'HY', 'AY', 'HST', 'AST'] if c in df.columns]
                df = df[base + extra].dropna(subset=base)
                if len(df) > 10:
                    return df
        except Exception:
            continue
    return None

@st.cache_data(ttl=1800)
def carica_prossime_partite(lega, squadre_valide):
    if lega not in FIXTURE_URLS:
        return []
    try:
        r = requests.get(FIXTURE_URLS[lega], timeout=8)
        if r.status_code == 200:
            dati = r.json()
            oggi = datetime.now(timezone.utc).replace(tzinfo=None)
            limite = oggi + timedelta(days=10)
            prossime = []
            for m in dati:
                if m.get("HomeTeamScore") is None:
                    data_str = m.get("DateUtc", "")[:19]
                    try:
                        dt = datetime.strptime(data_str, "%Y-%m-%d %H:%M:%S")
                        if oggi - timedelta(hours=2) <= dt <= limite:
                            c = normalizza_nome(m["HomeTeam"], squadre_valide)
                            t = normalizza_nome(m["AwayTeam"], squadre_valide)
                            if c and t and c != t:
                                minuti_al_via = int((dt - oggi).total_seconds() / 60)
                                prossime.append((dt.strftime("%d/%m %H:%M"), c, t, minuti_al_via))
                    except Exception:
                        continue
            return prossime[:10]
    except Exception:
        pass
    return []

@st.cache_data(ttl=600)
def scarica_formazioni_ufficiali(api_key, league_id):
    if not api_key:
        return {}
    headers = {"x-apisports-key": api_key}
    oggi_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    url_fix = f"https://api-sports.io{league_id}&season=2026&date={oggi_str}"
    risultati_lineup = {}
    try:
        r = requests.get(url_fix, headers=headers, timeout=10)
        if r.status_code == 200:
            fixtures = r.json().get("response", [])
            for f in fixtures:
                fix_id = f["fixture"]["id"]
                home_name = f["teams"]["home"]["name"]
                away_name = f["teams"]["away"]["name"]
                r_lin = requests.get(f"https://api-sports.io{fix_id}", headers=headers, timeout=8)
                if r_lin.status_code == 200:
                    lin_data = r_lin.json().get("response", [])
                    if len(lin_data) == 2:
                        titolari_casa = [p["player"]["name"] for p in lin_data[0].get("startXI", [])]
                        panchina_casa = [p["player"]["name"] for p in lin_data[0].get("substitutes", [])]
                        titolari_trasf = [p["player"]["name"] for p in lin_data[1].get("startXI", [])]
                        panchina_trasf = [p["player"]["name"] for p in lin_data[1].get("substitutes", [])]
                        
                        attaccanti_casa = [p["player"]["name"] for p in lin_data[0].get("startXI", []) if p["player"].get("pos") == "F"]
                        attaccanti_trasf = [p["player"]["name"] for p in lin_data[1].get("startXI", []) if p["player"].get("pos") == "F"]

                        risultati_lineup[(home_name, away_name)] = {
                            "titolari_casa": titolari_casa,
                            "panchina_casa": panchina_casa,
                            "titolari_trasf": titolari_trasf,
                            "panchina_trasf": panchina_trasf,
                            "attaccanti_casa": attaccanti_casa if attaccanti_casa else titolari_casa[-2:],
                            "attaccanti_trasf": attaccanti_trasf if attaccanti_trasf else titolari_trasf[-2:],
                            "modulo_casa": lin_data[0].get("formation", "N/D"),
                            "modulo_trasf": lin_data[1].get("formation", "N/D")
                        }
    except Exception:
        pass
    return risultati_lineup

def analizza_partita(df, casa, trasferta, fattore_formazione_casa=1.0, fattore_formazione_trasf=1.0):
    m_casa = df['FTHG'].mean()
    m_trasf = df['FTAG'].mean()

    df_c = df[df['HomeTeam'] == casa]
    df_t = df[df['AwayTeam'] == trasferta]

    att_c = ((df_c['FTHG'].mean() / m_casa) * 0.6 + (df_c.tail(5)['FTHG'].mean() / m_casa) * 0.4) if len(df_c) > 0 else 1.0
    dif_c = ((df_c['FTAG'].mean() / m_trasf) * 0.6 + (df_c.tail(5)['FTAG'].mean() / m_trasf) * 0.4) if len(df_c) > 0 else 1.0
    att_t = ((df_t['FTAG'].mean() / m_trasf) * 0.6 + (df_t.tail(5)['FTAG'].mean() / m_trasf) * 0.4) if len(df_t) > 0 else 1.0
    dif_t = ((df_t['FTHG'].mean() / m_casa) * 0.6 + (df_t.tail(5)['FTHG'].mean() / m_casa) * 0.4) if len(df_t) > 0 else 1.0

    xg_c = (att_c * fattore_formazione_casa) * dif_t * m_casa
    xg_t = (att_t * fattore_formazione_trasf) * dif_c * m_trasf

    max_g = 8
    p_c = [poisson.pmf(i, xg_c) for i in range(max_g)]
    p_t = [poisson.pmf(i, xg_t) for i in range(max_g)]
    mat = np.outer(p_c, p_t)

    p1 = np.sum(np.tril(mat, -1)) * 100
    px = np.sum(np.diag(mat)) * 100
    p2 = np.sum(np.triu(mat, 1)) * 100

    def ov_un(soglia):
        u = sum(mat[i, j] for i in range(max_g) for j in range(max_g) if i + j < soglia)
        return (1 - u) * 100, u * 100

    ov05, un05 = ov_un(0.5)
    ov15, un15 = ov_un(1.5)
    ov25, un25 = ov_un(2.5)
    ov35, un35 = ov_un(3.5)
    ov45, un45 = ov_un(4.5)

    mg13 = sum(mat[i, j] for i in range(max_g) for j in range(max_g) if 1 <= i + j <= 3) * 100
    mg24 = sum(mat[i, j] for i in range(max_g) for j in range(max_g) if 2 <= i + j <= 4) * 100

    nogol = (np.sum(mat[0, :]) + np.sum(mat[:, 0]) - mat[0, 0]) * 100
    gol = 100 - nogol

    c1_ov15 = sum(mat[i, j] for i in range(max_g) for j in range(max_g) if i > j and (i + j) >= 2) * 100
    c2_ov15 = sum(mat[i, j] for i in range(max_g) for j in range(max_g) if j > i and (i + j) >= 2) * 100
    c1_gol = sum(mat[i, j] for i in range(1, max_g) for j in range(1, max_g) if i > j) * 100
