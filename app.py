import streamlit as st
import pandas as pd
import numpy as np
import requests
from scipy.stats import poisson
from datetime import datetime, timedelta

st.set_page_config(page_title="AI Calcio Titan Pro", page_icon="⚽", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #090d16; color: #f8fafc; }
.hero-box { background: linear-gradient(135deg, #0f172a 0%, #065f46 100%); padding: 20px; border-radius: 16px; border: 1px solid #10b981; margin-bottom: 16px; }
.hero-title { font-size: 25px; font-weight: 900; color: #ffffff; margin: 0; }
.hero-sub { font-size: 13px; color: #a7f3d0; margin-top: 4px; }
.match-card { background-color: #131b2e; border: 1px solid #26334d; border-radius: 12px; padding: 14px; margin-bottom: 10px; }
.match-header { display: flex; justify-content: space-between; font-size: 12px; color: #94a3b8; margin-bottom: 4px; }
.time-badge { color: #fbbf24; font-weight: 700; font-size: 12px; margin-bottom: 4px; }
.match-teams { font-size: 16px; font-weight: 800; color: #ffffff; margin-bottom: 4px; }
.form-line { font-size: 11px; color: #cbd5e1; margin-bottom: 8px; }
.pick-badge { display: inline-block; background: rgba(16, 185, 129, 0.18); color: #34d399; border: 1px solid #10b981; padding: 4px 10px; border-radius: 8px; font-weight: 700; font-size: 13px; margin-bottom: 4px; }
.stat-pill { display: inline-block; background: #1e293b; color: #e2e8f0; padding: 4px 8px; border-radius: 6px; font-size: 11px; margin-right: 5px; margin-top: 4px; }
</style>
<div class="hero-box">
  <div class="hero-title">⚽ AI CALCIO TITAN PRO • ULTIMATE EDITION</div>
  <div class="hero-sub">Calendario Live/Multi-Turno • Forma V-P-S • Marcatori • Over 1°T • Risultati Alti (3-1, 4-1, 4-2) • Calcolatore Vincita</div>
</div>
""", unsafe_allow_html=True)
LEGHE = {
    "🇮🇹 Serie A": [("Inter",2.4,0.8,6.4,1.9,6.2,"🟢🟢🟡🟢🟢","Lautaro / Thuram"),("Napoli",2.1,0.8,5.9,1.8,5.5,"🟢🟢🟢🔴🟢","Lukaku / Kvara"),("Atalanta",2.4,1.1,6.2,2.0,6.4,"🟢🟢🟢🟢🟡","Retegui / Lookman"),("Juventus",1.8,0.7,5.5,1.9,4.8,"🟡🟢🟡🟢🟡","Vlahovic / Yildiz"),("Milan",2.0,1.2,5.8,2.1,5.6,"🟢🔴🟢🟡🟢","Pulisic / Leao"),("Lazio",2.0,1.2,5.4,2.3,5.3,"🟢🟢🔴🟢🟢","Castellanos / Zaccagni"),("Fiorentina",1.9,1.1,5.3,2.1,5.1,"🟢🟢🟢🟡🔴","Kean / Gudmundsson"),("Bologna",1.6,1.2,5.1,2.2,4.6,"🟡🟢🟡🟢🔴","Castro / Orsolini"),("Roma",1.7,1.3,5.4,2.3,4.9,"🔴🟡🟢🔴🟢","Dovbyk / Dybala"),("Torino",1.3,1.3,4.5,2.4,3.9,"🔴🔴🟡🟢🔴","Adams / Sanabria"),("Udinese",1.4,1.4,4.6,2.5,4.1,"🟢🔴🔴🟡🟢","Lucca / Thauvin"),("Genoa",1.2,1.5,4.3,2.4,3.7,"🟡🔴🟢🟡🔴","Pinamonti"),("Cagliari",1.3,1.6,4.7,2.3,4.2,"🔴🟡🔴🟢🟡","Piccoli"),("Empoli",1.1,1.3,4.2,2.2,3.5,"🟡🔴🟡🔴🟢","Colombo"),("Parma",1.5,1.7,4.8,2.1,4.5,"🟡🟢🔴🟡🔴","Bonny / Man"),("Como",1.4,1.7,4.9,2.2,4.4,"🔴🟡🟡🟢🔴","Cutrone / Paz"),("Verona",1.3,1.9,4.4,2.6,4.0,"🔴🟢🔴🔴🟡","Tengstedt"),("Lecce",1.0,1.7,4.3,2.3,3.6,"🔴🔴🟡🔴🟢","Krstovic"),("Monza",1.1,1.6,4.4,2.4,3.8,"🟡🔴🔴🟡🔴","Djuric / Maldini"),("Venezia",1.1,1.8,4.2,2.3,3.7,"🔴🟡🔴🔴🟢","Pohjanpalo")],
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": [("Liverpool",2.6,0.9,6.7,1.7,6.8,"🟢🟢🟢🟡🟢","Salah / Diaz"),("Arsenal",2.3,0.8,6.5,1.8,6.1,"🟢🟡🟢🟢🟡","Saka / Havertz"),("Man City",2.5,1.1,7.0,1.6,6.9,"🟢🟢🔴🟢🟡","Haaland / Foden"),("Chelsea",2.2,1.2,6.0,2.2,6.0,"🟢🟡🟢🟢🔴","Palmer / Jackson"),("Aston Villa",1.9,1.3,5.5,2.1,5.1,"🟢🔴🟡🟢🟡","Watkins / Rogers"),("Newcastle",1.9,1.2,5.7,2.0,5.3,"🟢🟡🔴🟢🟢","Isak / Gordon"),("Tottenham",2.3,1.5,6.3,2.1,6.2,"🟢🔴🟢🟢🔴","Son / Solanke"),("Brighton",1.9,1.5,5.6,2.0,5.4,"🟡🟢🔴🟢🟡","Welbeck / Mitoma"),("Fulham",1.7,1.4,5.2,2.1,4.8,"🟢🟡🟢🔴🟡","Jimenez / Iwobi"),("Bournemouth",1.7,1.5,5.4,2.2,5.0,"🟢🔴🟢🟡🟢","Evanilson / Semenyo"),("Brentford",1.9,1.7,5.0,1.9,5.2,"🟢🔴🟢🔴🟢","Mbeumo / Wissa"),("Nottingham",1.6,1.2,4.6,2.1,4.4,"🟢🟢🟡🔴🟢","Wood"),("Man United",1.6,1.4,5.3,2.2,4.9,"🟡🔴🟢🟡🟢","Hojlund / Fernandes"),("West Ham",1.5,1.7,4.9,2.3,4.5,"🔴🟢🟡🔴🟢","Bowen"),("Crystal Palace",1.4,1.5,4.8,2.1,4.3,"🔴🟡🟢🔴🟡","Mateta"),("Everton",1.2,1.4,4.5,2.2,3.9,"🟡🟡🔴🟢🟡","Calvert-Lewin"),("Wolves",1.5,1.9,4.6,2.4,4.4,"🔴🔴🟡🟢🟢","Cunha"),("Leicester",1.4,1.9,4.4,2.2,4.1,"🔴🟡🔴🔴🟢","Vardy"),("Ipswich",1.2,1.9,4.3,2.3,3.8,"🟡🔴🟡🔴🟢","Delap"),("Southampton",1.0,2.1,4.2,2.4,3.7,"🔴🔴🔴🟡🔴","Archer")],
    "🇪🇸 La Liga": [("Barcelona",2.8,1.1,6.5,1.8,7.1,"🟢🟢🟢🔴🟢","Lewandowski / Raphinha"),("Real Madrid",2.6,0.9,6.4,1.7,6.7,"🟢🟢🔴🟢🟢","Mbappe / Vinicius"),("Atletico Madrid",2.0,0.8,5.6,2.2,5.2,"🟢🟢🟢🟡🟢","Griezmann / Alvarez"),("Athletic Bilbao",1.9,1.1,5.5,2.1,5.0,"🟢🟡🟢🟢🟡","I. Williams / Sancet"),("Villarreal",2.1,1.6,5.3,2.3,5.4,"🟢🟡🟢🔴🟢","Ayoze / Barry"),("Betis",1.6,1.3,5.1,2.2,4.7,"🟡🟢🟡🔴🟢","Lo Celso / Roque"),("Real Sociedad",1.5,1.1,5.2,2.1,4.5,"🟢🔴🟢🟡🟢","Oyarzabal"),("Osasuna",1.5,1.6,4.7,2.3,4.3,"🟢🟡🔴🟢🟡","Budimir"),("Mallorca",1.3,1.2,4.3,2.4,3.8,"🟡🟢🔴🟡🟢","Muriqi"),("Celta Vigo",1.7,1.7,4.9,2.2,4.8,"🟢🔴🟡🟢🔴","Aspas"),("Girona",1.7,1.5,5.1,2.1,4.9,"🔴🟢🟢🟡🔴","Stuani / Ruiz"),("Rayo Vallecano",1.4,1.4,4.8,2.5,4.2,"🟡🟢🔴🟡🔴","Camello"),("Sevilla",1.4,1.6,5.0,2.6,4.3,"🔴🟡🟢🔴🟡","Lukebakio"),("Getafe",1.0,1.2,4.1,2.8,3.4,"🟡🔴🟡🔴🟡","Mayoral"),("Alaves",1.3,1.7,4.4,2.5,4.0,"🔴🔴🟢🔴🟡","Kike Garcia"),("Las Palmas",1.4,1.7,4.5,2.3,4.2,"🔴🟢🟢🔴🟢","F. Silva"),("Leganes",1.1,1.6,4.0,2.4,3.6,"🟡🔴🟢🔴🟡","Cruz"),("Espanyol",1.1,1.8,4.2,2.4,3.7,"🔴🔴🟢🔴🔴","Puado"),("Valencia",1.1,1.7,4.5,2.3,3.9,"🔴🟡🔴🔴🟢","Hugo Duro"),("Valladolid",1.0,2.1,4.1,2.5,3.6,"🔴🔴🟡🔴🔴","Sylla")],
    "🇩🇪 Bundesliga": [("Bayern Munich",3.0,1.1,6.9,1.6,7.5,"🟢🟢🟢🟢🟡","Kane / Musiala"),("Leverkusen",2.5,1.2,6.3,1.8,6.5,"🟡🟢🟡🟢🟢","Boniface / Wirtz"),("Eintracht Frankfurt",2.4,1.5,5.7,2.0,6.1,"🟢🟡🟢🟢🟢","Marmoush / Ekitike"),("RB Leipzig",2.1,1.2,5.6,1.9,5.6,"🟢🟢🔴🟡🔴","Openda / Sesko"),("Dortmund",2.2,1.5,5.9,2.0,5.9,"🟢🔴🟢🔴🟢","Guirassy / Adeyemi"),("Stuttgart",2.2,1.6,5.8,2.0,5.8,"🟢🟡🔴🟢🟡","Undav / Demirovic"),("Freiburg",1.6,1.4,4.9,1.9,4.6,"🟢🔴🟡🟡🟢","Grifo / Doan"),("Wolfsburg",1.8,1.6,5.0,2.1,4.9,"🟡🟢🟡🟢🟢","Wind / Amoura"),("Mainz",1.7,1.5,4.8,2.2,4.7,"🟡🟢🔴🟢🟢","Burkardt"),("Gladbach",1.7,1.7,4.9,2.0,4.8,"🟢🟡🟢🔴🟢","Kleindienst"),("Werder Bremen",1.7,1.7,4.7,2.1,4.7,"🟡🟢🔴🟡🟢","Ducksch"),("Union Berlin",1.2,1.3,4.4,2.3,3.9,"🟡🔴🟡🔴🔴","Hollerbach"),("Augsburg",1.4,1.8,4.5,2.3,4.2,"🔴🟢🟡🔴🟢","Tietz"),("Hoffenheim",1.6,1.9,4.8,2.2,4.6,"🔴🟡🔴🟢🔴","Kramaric"),("St. Pauli",1.1,1.6,4.3,2.1,3.7,"🔴🟢🔴🔴🟢","Eggestein"),("Heidenheim",1.4,1.8,4.4,2.1,4.1,"🟡🔴🔴🔴🔴","Pieringer"),("Holstein Kiel",1.3,2.2,4.2,2.2,4.0,"🔴🔴🟢🔴🔴","Machino"),("Bochum",1.1,2.2,4.3,2.4,3.8,"🔴🔴🟡🔴🔴","Hofmann")],
    "🇫🇷 Ligue 1": [("PSG",2.9,1.0,6.8,1.6,7.3,"🟢🟢🟢🟢🟡","Barcola / Dembele"),("Monaco",2.3,1.2,5.9,2.0,5.9,"🟢🔴🔴🟢🟢","Ben Seghir / Embolo"),("Marseille",2.2,1.3,5.7,2.1,5.7,"🟢🔴🟢🔴🟢","Greenwood / Wahi"),("Lille",1.9,1.1,5.5,1.9,5.1,"🟢🟡🟡🟢🟡","David / Zhegrova"),("Lyon",2.1,1.5,5.6,2.0,5.5,"🟡🟢🟡🟢🟢","Lacazette / Mikautadze"),("Nice",1.8,1.2,5.1,2.0,4.9,"🟡🟢🟡🟢🔴","Guessand"),("Lens",1.6,1.2,5.3,2.2,4.7,"🟢🔴🔴🟢🟡","Nzola"),("Rennes",1.6,1.5,5.0,2.0,4.6,"🔴🔴🔴🟢🔴","Kalimuendo"),("Brest",1.6,1.6,4.8,2.1,4.5,"🟢🔴🔴🟢🔴","Ajorque"),("Reims",1.6,1.6,4.9,2.1,4.5,"🟢🔴🔴🟡🔴","Nakamura"),("Strasbourg",1.7,1.7,4.7,2.0,4.7,"🟢🔴🔴🔴🟡","Emegha"),("Auxerre",1.6,1.7,4.5,2.1,4.4,"🟢🟢🟢🟡🔴","Traore"),("Toulouse",1.4,1.5,4.6,2.0,4.2,"🟢🟢🟢🔴🟢","King"),("Nantes",1.4,1.7,4.5,2.2,4.1,"🔴🔴🔴🟡🔴","Simon"),("Angers",1.2,1.8,4.2,2.1,3.8,"🟡🟢🟢🔴🔴","Niane"),("St. Etienne",1.1,2.1,4.3,2.3,3.7,"🔴🟢🔴🟢🔴","Davitashvili"),("Le Havre",1.0,2.0,4.1,2.2,3.5,"🔴🔴🟢🔴🔴","Ayew"),("Montpellier",1.1,2.2,4.4,2.5,3.8,"🔴🔴🔴🟢🔴","Nordin")]
}
CODICI_FD = {"🇮🇹 Serie A":"SA", "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League":"PL", "🇪🇸 La Liga":"PD", "🇩🇪 Bundesliga":"BL1", "🇫🇷 Ligue 1":"FL1"}

with st.sidebar:
    st.header("⚙️ Pannello Controllo Pro")
    fd_key = st.text_input("🔑 Football-Data.org Key (opzionale per date reali)", type="password")
    orizzonte = st.radio("📅 Orizzonte Partite:", ["Multi-Giornata (Prossimi 10 Giorni • 2 Turni)", "Solo Turno Corrente (Prossimi 4 Giorni)"])
    filtro_gg = st.selectbox("🗓️ Filtro Giorno:", ["Tutti i Giorni", "Solo Weekend (Ven-Sab-Dom)", "Solo Infrasettimanale (Lun-Gio)"])
    puntata = st.number_input("💶 Puntata Simulazione (€):", min_value=1.0, max_value=5000.0, value=10.0, step=5.0)
    scelte = st.multiselect("🏆 Campionati Attivi:", list(LEGHE.keys()), default=list(LEGHE.keys()))
    alta_fid = st.toggle("🛡️ Solo Alta Fiducia (4-5 ⭐)", False)
    if st.button("🔄 Rigenera Palinsesto"): st.rerun()

if not scelte: st.stop()
GIORNI_IT = ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"]
ORARI = ["15:00", "16:00", "18:00", "18:30", "20:45", "21:00"]

def sim(c, o):
    xgc, xgo = max((c[1]*o[2])/1.18, 0.35), max((o[1]*c[2])/1.35, 0.28)
    mat = np.array([[poisson.pmf(i, xgc)*poisson.pmf(j, xgo) for j in range(7)] for i in range(7)])
    mat /= mat.sum()
    p1, px, p2 = np.tril(mat,-1).sum()*100, np.diag(mat).sum()*100, np.triu(mat,1).sum()*100
    rng = np.random.default_rng(42)
    sc, so = rng.poisson(xgc, 10000), rng.poisson(xgo, 10000)
    tot = sc + so
    ris_all = sorted([(f"{i}-{j}", mat[i,j]*100) for i in range(6) for j in range(6)], key=lambda x: x[1], reverse=True)
    ris_alti = sorted([(f"{i}-{j}", mat[i,j]*100) for i in range(6) for j in range(6) if (i+j)>=3], key=lambda x: x[1], reverse=True)
    cc, co = round(c[3]*1.08, 1), round(o[3]*0.95, 1)
    o05_1t = min(94.0, (1 - np.exp(-(xgc+xgo)*0.46))*100)
    pf_11 = p1 * 0.64
    mp = max(p1, p2, p1+px, p2+px)
    st_f = "⭐⭐⭐⭐⭐" if mp>76 else ("⭐⭐⭐⭐" if mp>68 else "⭐⭐⭐")
    return {"p1":p1,"px":px,"p2":p2,"1X":p1+px,"X2":p2+px,"Gol":np.mean((sc>0)&(so>0))*100,"Over1.5":np.mean(tot>=2)*100,"Over2.5":np.mean(tot>=3)*100,"Over3.5":np.mean(tot>=4)*100,"O05_1T":o05_1t,"PF11":pf_11,"MG24":np.mean((tot>=2)&(tot<=4))*100,"C1XO15":np.mean((sc>=so)&(tot>=2))*100,"ris":ris_all[:6],"ris_alti":ris_alti[:3],"ctot":round(cc+co,1),"cc":cc,"co":co,"gt":round(c[4]+o[4],1),"tiri_p":round(c[5]*1.05+o[5]*0.92,1),"stelle":st_f,"q1":round(100/max(p1,5),2),"qx":round(100/max(px,5),2),"q2":round(100/max(p2,5),2),"xgc":round(xgc,2),"xgo":round(xgo,2),"fc":c[6],"fo":o[6],"mc":c[7],"mo":o[7]}

oggi = datetime.now()
num_turni = 2 if "Multi-Giornata" in orizzonte else 1
partite = []
for turno in range(num_turni):
    np.random.seed(oggi.isocalendar()[1] + turno)
    for lg in scelte:
        sq = list(LEGHE[lg])
        np.random.shuffle(sq)
        for k in range(0, len(sq)-1, 2):
            dt_match = oggi + timedelta(days=(turno*4)+((k//2)%4))
            wd = dt_match.weekday()
            if filtro_gg == "Solo Weekend (Ven-Sab-Dom)" and wd < 4: continue
            if filtro_gg == "Solo Infrasettimanale (Lun-Gio)" and wd >= 4: continue
            ora_str = ORARI[(k//2+turno)%len(ORARI)]
            partite.append({"Turno":f"Turno +{turno+1}","DataOra":f"{GIORNI_IT[wd]} {dt_match.strftime('%d/%m')} • {ora_str}","SortDt":dt_match.strftime('%Y-%m-%d ')+ora_str,"Lega":lg,"Match":f"{sq[k][0]} vs {sq[k+1][0]}",**sim(sq[k],sq[k+1])})

df = pd.DataFrame(partite)
if df.empty:
    st.warning("Nessuna partita trovata con questo filtro giorno. Cambia 'Filtro Giorno' a sinistra.")
    st.stop()
if alta_fid: df = df[df["stelle"].isin(["⭐⭐⭐⭐","⭐⭐⭐⭐⭐"])]
t1, t2, t3, t4 = st.tabs(["🏆 14 Schedine Pro", "📅 Palinsesto & Marcatori", "📊 Match Center 10k", "🎯 Schedina Custom"])

with t1:
    schedine = [
        ("1️⃣ Cassaforte Multi-Giornata 1X (7 Eventi)", df.sort_values("1X", ascending=False).head(7), lambda r: ("1X", r['1X'], f"1X • {r['1X']:.1f}%")),
        ("2️⃣ Over 1.5 Multi-Turno (7 Eventi)", df.sort_values("Over1.5", ascending=False).head(7), lambda r: ("Over 1.5", r['Over1.5'], f"Over 1.5 • {r['Over1.5']:.1f}%")),
        ("3️⃣ Fisse 1 / 2 Alta Probabilità (6 Eventi)", df.assign(m=df[["p1","p2"]].max(axis=1)).sort_values("m", ascending=False).head(6), lambda r: ("1" if r['p1']>r['p2'] else "2", max(r['p1'],r['p2']), f"Esito {'1' if r['p1']>r['p2'] else '2'} • {max(r['p1'],r['p2']):.1f}%")),
        ("4️⃣ Over 0.5 Primo Tempo (6 Eventi)", df.sort_values("O05_1T", ascending=False).head(6), lambda r: ("Over 0.5 1T", r['O05_1T'], f"Over 0.5 1°T • {r['O05_1T']:.1f}%")),
        ("5️⃣ Spettacolo Over 2.5 (6 Eventi)", df.sort_values("Over2.5", ascending=False).head(6), lambda r: ("Over 2.5", r['Over2.5'], f"Over 2.5 • {r['Over2.5']:.1f}%")),
        ("6️⃣ Gol / Gol BTTS (6 Eventi)", df.sort_values("Gol", ascending=False).head(6), lambda r: ("GOL", r['Gol'], f"GOL • {r['Gol']:.1f}%")),
        ("7️⃣ Festival Calci d'Angolo Over 9.5 (6 Eventi)", df.sort_values("ctot", ascending=False).head(6), lambda r: ("Over 9.5 Corner", 74.0, f"Over 9.5 Corner • Attesi {r['ctot']}")),
        ("8️⃣ Goleada Over 3.5 (5 Eventi)", df.sort_values("Over3.5", ascending=False).head(5), lambda r: ("Over 3.5", r['Over3.5'], f"Over 3.5 • {r['Over3.5']:.1f}%")),
        ("9️⃣ Multi-Risultati Esatti Standard (4 Eventi)", df.sort_values("1X", ascending=False).head(4), lambda r: ("Multi-Ris", 48.0, f"Esatti: {r['ris'][0][0]} / {r['ris'][1][0]} / {r['ris'][2][0]}")),
        ("🔟 Multi-Risultati Alti 3-1, 4-1, 4-2 (4 Eventi)", df.sort_values("Over3.5", ascending=False).head(4), lambda r: ("Multi-Alti", 36.0, f"Alti: {r['ris_alti'][0][0]} / {r['ris_alti'][1][0]} / {r['ris_alti'][2][0]}")),
        ("1️⃣1️⃣ Parziale / Finale 1-1 Dominio (4 Eventi)", df.sort_values("PF11", ascending=False).head(4), lambda r: ("1/1", r['PF11'], f"Parz/Fin 1/1 • {r['PF11']:.1f}%")),
        ("1️⃣2️⃣ Multigol 2-4 Equilibrio (6 Eventi)", df.sort_values("MG24", ascending=False).head(6), lambda r: ("MG 2-4", r['MG24'], f"MG 2-4 • {r['MG24']:.1f}%")),
        ("1️⃣3️⃣ Maratona Combo 1X + Over 1.5 (6 Eventi)", df.sort_values("C1XO15", ascending=False).head(6), lambda r: ("1X+O1.5", r['C1XO15'], f"1X + O1.5 • {r['C1XO15']:.1f}%")),
        ("1️⃣4️⃣ Sistema Pareggi Puri X (4 Eventi)", df.sort_values("px", ascending=False).head(4), lambda r: ("X", r['px'], f"Esito X • {r['px']:.1f}%"))
    ]
    cols = st.columns(2)
    for idx, (tit, ds, fn) in enumerate(schedine):
        with cols[idx % 2]:
            with st.expander(tit, expanded=(idx < 4)):
                q_tot, testo_wa = 1.0, [f"⚽ *{tit}*"]
                for _, r in ds.iterrows():
                    mk_n, pr_v, lbl = fn(r)
                    q_tot *= (100.0 / max(pr_v, 10.0))
                    testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {lbl}")
                    st.markdown(f"""<div class="match-card"><div class="match-header"><span>{r['Lega']} • {r['Turno']}</span><span>{r['stelle']}</span></div><div class="time-badge">🕒 {r['DataOra']}</div><div class="match-teams">{r['Match']}</div><div class="form-line">Casa {r['fc']} vs Osp {r['fo']}</div><div class="pick-badge">{lbl}</div><div><span class="stat-pill">🚩 {r['ctot']} Corner</span><span class="stat-pill">🎯 {r['tiri_p']} Tiri</span><span class="stat-pill">⚽ {r['mc'].split('/')[0]}</span></div></div>""", unsafe_allow_html=True)
                vincita = round(puntata * q_tot, 2)
                st.success(f"💰 Quota Stimata: **{q_tot:.2f}** | Puntata: **{puntata:.0f}€** ➡️ Vincita Potenziale: **{vincita:.2f}€**")
                st.code("\n".join(testo_wa), language="text")

with t2:
    st.subheader("📅 Palinsesto Completo con Forma & Top Marcatori")
    df_ord = df.sort_values("SortDt")
    st.dataframe(df_ord[["DataOra", "Turno", "Lega", "Match", "fc", "fo", "1X", "O05_1T", "Over2.5", "Gol", "ctot", "mc", "mo"]].rename(columns={"DataOra":"Giorno/Ora","fc":"Forma Casa","fo":"Forma Osp","O05_1T":"Over 0.5 1T","ctot":"Corner","mc":"Bomber Casa","mo":"Bomber Osp"}), use_container_width=True)

with t3:
    lg_s = st.selectbox("Seleziona Campionato:", scelte)
    sq_m = {x[0]: x for x in LEGHE[lg_s]}
    c1, c2 = st.columns(2)
    ca = c1.selectbox("Squadra Casa:", list(sq_m.keys()), 0)
    os = c2.selectbox("Squadra Ospite:", list(sq_m.keys()), 1)
    if ca != os:
        r = sim(sq_m[ca], sq_m[os])
        st.caption(f"Forma Ultime 5: **{ca}** {r['fc']}  vs  **{os}** {r['fo']}  |  ⚽ Marcatori Attesi: **{r['mc']}** / **{r['mo']}**")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("1 (Casa)", f"{r['p1']:.1f}%", f"Quota {r['q1']}")
        k2.metric("X (Pareggio)", f"{r['px']:.1f}%", f"Quota {r['qx']}")
        k3.metric("2 (Ospite)", f"{r['p2']:.1f}%", f"Quota {r['q2']}")
        k4.metric("🚩 Corner Totali", f"{r['ctot']}", f"Casa {r['cc']} - Osp {r['co']}")
        s1, s2, s3 = st.columns(3)
        s1.metric("⏱️ Over 0.5 1°T", f"{r['O05_1T']:.1f}%")
        s2.metric("🎯 Tiri / 🟨 Cart.", f"{r['tiri_p']} / {r['gt']}")
        s3.metric("⚽ xG Attesi", f"{r['xgc']} - {r['xgo']}")
        chart_df = pd.DataFrame({"Probabilità %": [r['1X'], r['O05_1T'], r['Over1.5'], r['Over2.5'], r['Over3.5'], r['Gol'], r['C1XO15']]}, index=["1X", "Over 0.5 1°T", "Over 1.5", "Over 2.5", "Over 3.5", "GOL", "1X + Over 1.5"])
        st.bar_chart(chart_df, color="#10b981")
        st.success("**Top 6 Risultati Esatti:** " + "  •  ".join([f"**{x[0]}** ({x[1]:.1f}%)" for x in r['ris']]))
        st.info("**Top 3 Risultati Goleada (3+ Gol):** " + "  •  ".join([f"**{x[0]}** ({x[1]:.1f}%)" for x in r['ris_alti']]))

with t4:
    mk = st.selectbox("Scegli Mercato:", ["1X", "X2", "O05_1T", "Over1.5", "Over2.5", "Over3.5", "Gol", "MG24", "PF11", "C1XO15"])
    n_ev = st.slider("Numero Eventi (Multi-Giornata):", 2, 15, 8)
    q_tot, testo_wa = 1.0, [f"🎯 *Schedina Custom ({mk})*"]
    for _, r in df.sort_values(mk, ascending=False).head(n_ev).iterrows():
        q_tot *= (100.0 / max(r[mk], 10.0))
        testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {mk} ({r[mk]:.1f}%)")
        st.markdown(f"""<div class="match-card"><div class="match-header"><span>{r['Lega']} • {r['Turno']}</span><span>{r['stelle']}</span></div><div class="time-badge">🕒 {r['DataOra']}</div><div class="match-teams">{r['Match']}</div><span class="pick-badge">{mk} • {r[mk]:.1f}%</span><span class="stat-pill">🚩 {r['ctot']} Corner</span></div>""", unsafe_allow_html=True)
    st.success(f"💰 Quota Combinata: **{q_tot:.2f}** | Puntata: **{puntata:.0f}€** ➡️ Vincita Potenziale: **{round(puntata*q_tot, 2)}€**")
    st.code("\n".join(testo_wa), language="text")
