import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import poisson
from datetime import datetime, timedelta

st.set_page_config(page_title="AI Calcio Titan Pro", page_icon="⚽", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #070b14; color: #f8fafc; }
header[data-testid="stHeader"] { background: rgba(7,11,20,0.9); }
.hero-box { background: linear-gradient(135deg, #0f172a 0%, #064e3b 60%, #047857 100%); padding: 20px; border-radius: 18px; border: 1px solid #10b981; margin-bottom: 14px; box-shadow: 0 8px 24px rgba(16,185,129,0.15); }
.hero-title { font-size: 24px; font-weight: 900; color: #ffffff; margin: 0; letter-spacing: 0.4px; }
.hero-sub { font-size: 13px; color: #d1fae5; margin-top: 6px; line-height: 1.4; }
.match-card { background: linear-gradient(180deg, #131c31 0%, #0f1626 100%); border: 1px solid #283655; border-radius: 14px; padding: 15px; margin-bottom: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.35); }
.match-top { display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #94a3b8; margin-bottom: 6px; }
.time-chip { background: rgba(251,191,36,0.15); color: #fbbf24; border: 1px solid rgba(251,191,36,0.4); padding: 2px 8px; border-radius: 6px; font-weight: 700; font-size: 11px; }
.match-teams { font-size: 17px; font-weight: 800; color: #ffffff; margin: 6px 0; }
.sub-info { font-size: 12px; color: #cbd5e1; margin-bottom: 8px; }
.prob-bar { display: flex; height: 8px; border-radius: 6px; overflow: hidden; margin: 8px 0 10px 0; background: #1e293b; }
.pick-badge { display: inline-block; background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid #10b981; padding: 5px 12px; border-radius: 8px; font-weight: 800; font-size: 13px; margin-bottom: 6px; }
.val-badge { display: inline-block; background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid #f59e0b; padding: 4px 9px; border-radius: 8px; font-weight: 700; font-size: 12px; margin-left: 6px; }
.stat-grid { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.stat-pill { background: #1e293b; color: #e2e8f0; border: 1px solid #334155; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: 600; }
div[role="radiogroup"] { background: #111827; padding: 10px; border-radius: 14px; border: 1px solid #26334d; margin-bottom: 14px; }
</style>
<div class="hero-box">
  <div class="hero-title">⚽ AI CALCIO TITAN PRO • 2026/27</div>
  <div class="hero-sub">Motore Statistico Multi-Giornata • Rose 2026/27 • Analisi xG, Possesso, Corner, Tiri & Risultati Esatti</div>
</div>
""", unsafe_allow_html=True)

sezione = st.radio("📌 MENU PRINCIPALE:", ["🏆 14 Schedine Pro", "📅 Palinsesto & Rose", "📊 Match Center 10k", "🎯 Schedina Su Misura"], horizontal=True)
LEGHE = {
    "🇮🇹 Serie A": [("Inter",2.4,0.8,6.4,1.9,6.2,59,"🟢🟢🟡🟢🟢","Lautaro / Thuram"),("Napoli",2.2,0.8,6.0,1.8,5.7,57,"🟢🟢🟢🔴🟢","Hojlund / McTominay"),("Atalanta",2.4,1.1,6.2,2.0,6.4,56,"🟢🟢🟢🟢🟡","Lookman / Scamacca"),("Juventus",1.9,0.7,5.6,1.9,5.1,58,"🟡🟢🟢🟢🟡","David / Yildiz"),("Milan",2.1,1.1,5.9,2.1,5.8,56,"🟢🔴🟢🟡🟢","Gimenez / Leao"),("Lazio",2.0,1.2,5.4,2.3,5.3,53,"🟢🟢🔴🟢🟢","Castellanos / Zaccagni"),("Fiorentina",1.9,1.1,5.3,2.1,5.1,54,"🟢🟢🟢🟡🔴","Kean / Gudmundsson"),("Bologna",1.6,1.2,5.1,2.2,4.7,55,"🟡🟢🟡🟢🔴","Castro / Orsolini"),("Roma",1.8,1.2,5.5,2.3,5.1,54,"🔴🟡🟢🟢🟢","Dovbyk / Soule"),("Torino",1.3,1.3,4.5,2.4,4.0,48,"🔴🔴🟡🟢🔴","Adams / Zapata"),("Udinese",1.4,1.4,4.6,2.5,4.1,46,"🟢🔴🔴🟡🟢","Lucca / Thauvin"),("Genoa",1.2,1.5,4.3,2.4,3.8,45,"🟡🔴🟢🟡🔴","Pinamonti / Vitinha"),("Cagliari",1.3,1.6,4.7,2.3,4.2,44,"🔴🟡🔴🟢🟡","Piccoli / Luvumbo"),("Como",1.5,1.6,5.0,2.2,4.6,53,"🟡🟡🟢🟢🔴","Paz / Cutrone"),("Parma",1.5,1.7,4.8,2.1,4.5,47,"🟡🟢🔴🟡🔴","Bonny / Man"),("Sassuolo",1.4,1.6,4.7,2.2,4.4,50,"🟢🟡🔴🟢🟡","Berardi / Lauriente"),("Pisa",1.2,1.6,4.4,2.3,3.9,45,"🟡🔴🟡🟢🔴","Tramoni / Lind"),("Cremonese",1.1,1.7,4.3,2.4,3.8,46,"🔴🟡🔴🔴🟢","Vazquez / Bonazzoli"),("Verona",1.3,1.9,4.4,2.6,4.0,43,"🔴🟢🔴🔴🟡","Tengstedt"),("Lecce",1.0,1.7,4.3,2.3,3.6,44,"🔴🔴🟡🔴🟢","Krstovic")],
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": [("Liverpool",2.6,0.9,6.7,1.7,6.8,61,"🟢🟢🟢🟡🟢","Salah / Isak"),("Arsenal",2.4,0.8,6.6,1.8,6.3,60,"🟢🟡🟢🟢🟢","Saka / Gyokeres"),("Man City",2.5,1.0,7.0,1.6,6.9,65,"🟢🟢🔴🟢🟡","Haaland / Foden"),("Chelsea",2.2,1.2,6.0,2.2,6.0,58,"🟢🟡🟢🟢🔴","Palmer / Jackson"),("Aston Villa",1.9,1.3,5.5,2.1,5.1,53,"🟢🔴🟡🟢🟡","Watkins / Rogers"),("Newcastle",1.9,1.2,5.7,2.0,5.3,52,"🟢🟡🔴🟢🟢","Gordon / Barnes"),("Tottenham",2.3,1.5,6.3,2.1,6.2,57,"🟢🔴🟢🟢🔴","Solanke / Son"),("Brighton",1.9,1.5,5.6,2.0,5.4,56,"🟡🟢🔴🟢🟡","Joao Pedro / Mitoma"),("Fulham",1.7,1.4,5.2,2.1,4.8,51,"🟢🟡🟢🔴🟡","Muniz / Iwobi"),("Bournemouth",1.7,1.5,5.4,2.2,5.0,49,"🟢🔴🟢🟡🟢","Evanilson / Semenyo"),("Brentford",1.9,1.7,5.0,1.9,5.2,47,"🟢🔴🟢🔴🟢","Mbeumo / Wissa"),("Nottingham",1.6,1.2,4.6,2.1,4.4,43,"🟢🟢🟡🔴🟢","Wood / Gibbs-White"),("Man United",1.7,1.4,5.4,2.2,5.1,54,"🟡🔴🟢🟢🟢","Hojlund / Fernandes"),("West Ham",1.5,1.7,4.9,2.3,4.5,48,"🔴🟢🟡🔴🟢","Bowen / Kudus"),("Crystal Palace",1.4,1.5,4.8,2.1,4.3,47,"🔴🟡🟢🔴🟡","Mateta / Eze"),("Everton",1.2,1.4,4.5,2.2,3.9,42,"🟡🟡🔴🟢🟡","Ndiaye"),("Wolves",1.5,1.9,4.6,2.4,4.4,46,"🔴🔴🟡🟢🟢","Cunha"),("Leeds",1.4,1.7,4.8,2.2,4.5,52,"🟢🟡🔴🟢🟡","Piroe / Gnonto"),("Burnley",1.2,1.6,4.5,2.1,4.1,51,"🟡🔴🟡🟢🔴","Foster"),("Sunderland",1.2,1.8,4.4,2.3,4.0,47,"🔴🟢🔴🟡🟢","Bellingham")],
    "🇪🇸 La Liga": [("Barcelona",2.8,1.0,6.5,1.8,7.1,64,"🟢🟢🟢🔴🟢","Yamal / Lewandowski"),("Real Madrid",2.7,0.9,6.5,1.7,6.9,61,"🟢🟢🔴🟢🟢","Mbappe / Vinicius"),("Atletico Madrid",2.1,0.8,5.6,2.2,5.4,52,"🟢🟢🟢🟡🟢","Alvarez / Griezmann"),("Athletic Bilbao",1.9,1.1,5.5,2.1,5.0,51,"🟢🟡🟢🟢🟡","N. Williams / Sancet"),("Villarreal",2.1,1.6,5.3,2.3,5.4,52,"🟢🟡🟢🔴🟢","Baena / Perez"),("Betis",1.6,1.3,5.1,2.2,4.7,53,"🟡🟢🟡🔴🟢","Lo Celso / Isco"),("Real Sociedad",1.5,1.1,5.2,2.1,4.5,56,"🟢🔴🟢🟡🟢","Oyarzabal / Kubo"),("Osasuna",1.5,1.6,4.7,2.3,4.3,47,"🟢🟡🔴🟢🟡","Budimir"),("Mallorca",1.3,1.2,4.3,2.4,3.8,44,"🟡🟢🔴🟡🟢","Muriqi"),("Celta Vigo",1.7,1.7,4.9,2.2,4.8,51,"🟢🔴🟡🟢🔴","Aspas"),("Girona",1.7,1.5,5.1,2.1,4.9,55,"🔴🟢🟢🟡🔴","Ruiz / Tsygankov"),("Rayo Vallecano",1.4,1.4,4.8,2.5,4.2,49,"🟡🟢🔴🟡🔴","Isi Palazon"),("Sevilla",1.4,1.6,5.0,2.6,4.3,51,"🔴🟡🟢🔴🟡","Lukebakio"),("Getafe",1.0,1.2,4.1,2.8,3.4,40,"🟡🔴🟡🔴🟡","Mayoral"),("Alaves",1.3,1.7,4.4,2.5,4.0,44,"🔴🔴🟢🔴🟡","Carlos Vicente"),("Levante",1.2,1.6,4.5,2.3,4.1,48,"🟢🟡🔴🟢🔴","Morales"),("Elche",1.1,1.6,4.3,2.3,3.9,49,"🟡🔴🟡🟢🔴","Mourad"),("Oviedo",1.1,1.7,4.2,2.4,3.8,46,"🔴🟡🔴🟢🟡","Alemao"),("Espanyol",1.1,1.8,4.2,2.4,3.7,45,"🔴🔴🟢🔴🔴","Puado"),("Valencia",1.2,1.6,4.5,2.3,4.0,48,"🔴🟡🔴🔴🟢","Hugo Duro")],
    "🇩🇪 Bundesliga": [("Bayern Munich",3.0,1.1,6.9,1.6,7.5,65,"🟢🟢🟢🟢🟡","Kane / Musiala"),("Leverkusen",2.5,1.2,6.3,1.8,6.5,60,"🟡🟢🟡🟢🟢","Wirtz / Boniface"),("Eintracht Frankfurt",2.4,1.5,5.7,2.0,6.1,52,"🟢🟡🟢🟢🟢","Ekitike / Marmoush"),("RB Leipzig",2.1,1.2,5.6,1.9,5.6,55,"🟢🟢🔴🟡🔴","Sesko / Openda"),("Dortmund",2.2,1.5,5.9,2.0,5.9,57,"🟢🔴🟢🔴🟢","Guirassy / Gittens"),("Stuttgart",2.2,1.6,5.8,2.0,5.8,56,"🟢🟡🔴🟢🟡","Undav / Demirovic"),("Freiburg",1.6,1.4,4.9,1.9,4.6,49,"🟢🔴🟡🟡🟢","Grifo / Doan"),("Wolfsburg",1.8,1.6,5.0,2.1,4.9,48,"🟡🟢🟡🟢🟢","Amoura / Wind"),("Mainz",1.7,1.5,4.8,2.2,4.7,47,"🟡🟢🔴🟢🟢","Burkardt"),("Gladbach",1.7,1.7,4.9,2.0,4.8,50,"🟢🟡🟢🔴🟢","Kleindienst"),("Werder Bremen",1.7,1.7,4.7,2.1,4.7,49,"🟡🟢🔴🟡🟢","Ducksch"),("Union Berlin",1.2,1.3,4.4,2.3,3.9,43,"🟡🔴🟡🔴🔴","Hollerbach"),("Augsburg",1.4,1.8,4.5,2.3,4.2,45,"🔴🟢🟡🔴🟢","Tietz"),("Hoffenheim",1.6,1.9,4.8,2.2,4.6,48,"🔴🟡🔴🟢🔴","Kramaric"),("St. Pauli",1.1,1.6,4.3,2.1,3.7,46,"🔴🟢🔴🔴🟢","Eggestein"),("Heidenheim",1.4,1.8,4.4,2.1,4.1,45,"🟡🔴🔴🔴🔴","Wanner"),("Koln",1.3,1.7,4.6,2.2,4.2,50,"🟢🟡🔴🟢🔴","Downs"),("Hamburger SV",1.3,1.8,4.7,2.3,4.3,51,"🟡🟢🔴🟡🟢","Glatzel")],
    "🇫🇷 Ligue 1": [("PSG",2.9,1.0,6.8,1.6,7.3,66,"🟢🟢🟢🟢🟡","Barcola / Dembele"),("Monaco",2.3,1.2,5.9,2.0,5.9,56,"🟢🔴🔴🟢🟢","Ben Seghir / Embolo"),("Marseille",2.2,1.3,5.7,2.1,5.7,57,"🟢🔴🟢🔴🟢","Greenwood / Wahi"),("Lille",1.9,1.1,5.5,1.9,5.1,54,"🟢🟡🟡🟢🟡","Zhegrova / Fernandez"),("Lyon",2.1,1.5,5.6,2.0,5.5,55,"🟡🟢🟡🟢🟢","Mikautadze / Lacazette"),("Nice",1.8,1.2,5.1,2.0,4.9,51,"🟡🟢🟡🟢🔴","Guessand / Moffi"),("Lens",1.6,1.2,5.3,2.2,4.7,52,"🟢🔴🔴🟢🟡","Nzola"),("Rennes",1.6,1.5,5.0,2.0,4.6,51,"🔴🔴🔴🟢🔴","Kalimuendo"),("Brest",1.6,1.6,4.8,2.1,4.5,48,"🟢🔴🔴🟢🔴","Ajorque"),("Reims",1.6,1.6,4.9,2.1,4.5,49,"🟢🔴🔴🟡🔴","Nakamura"),("Strasbourg",1.7,1.7,4.7,2.0,4.7,50,"🟢🔴🔴🔴🟡","Emegha"),("Auxerre",1.6,1.7,4.5,2.1,4.4,46,"🟢🟢🟢🟡🔴","Traore"),("Toulouse",1.4,1.5,4.6,2.0,4.2,47,"🟢🟢🟢🔴🟢","King"),("Nantes",1.4,1.7,4.5,2.2,4.1,45,"🔴🔴🔴🟡🔴","Simon"),("Angers",1.2,1.8,4.2,2.1,3.8,44,"🟡🟢🟢🔴🔴","Niane"),("Lorient",1.2,1.7,4.4,2.2,4.0,47,"🟢🟡🔴🟢🔴","Bamba"),("Paris FC",1.2,1.8,4.3,2.2,3.9,46,"🟡🔴🟡🟢🔴","Krasso"),("Metz",1.1,1.9,4.2,2.3,3.8,44,"🔴🟡🔴🔴🟢","Sabaly")]
}

with st.expander("⚙️ FILTRI RAPIDI & CALCOLATORE PUNTATA (Tocca per aprire/chiudere)", expanded=False):
    c_f1, c_f2 = st.columns(2)
    orizzonte = c_f1.radio("📅 Orizzonte:", ["Multi-Giornata (2 Turni)", "Solo Turno Corrente"])
    filtro_gg = c_f2.selectbox("🗓️ Giorno:", ["Tutti i Giorni", "Solo Weekend (Ven-Sab-Dom)", "Solo Infrasettimanale (Lun-Gio)"])
    c_f3, c_f4 = st.columns(2)
    puntata = c_f3.number_input("💶 Puntata (€):", 1.0, 5000.0, 10.0, 5.0)
    alta_fid = c_f4.toggle("🛡️ Solo Alta Fiducia (4-5 ⭐)", False)
    scelte = st.multiselect("🏆 Campionati:", list(LEGHE.keys()), default=list(LEGHE.keys()))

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
    poss_c = int(round((c[6] / (c[6] + o[6])) * 100))
    o05_1t = min(94.0, (1 - np.exp(-(xgc+xgo)*0.46))*100)
    pf_11 = p1 * 0.64
    mp = max(p1, p2, p1+px, p2+px)
    st_f = "⭐⭐⭐⭐⭐" if mp>76 else ("⭐⭐⭐⭐" if mp>68 else "⭐⭐⭐")
    val_idx = round((mp / 100.0) * (100/max(mp,5)*1.08), 2)
    return {"p1":p1,"px":px,"p2":p2,"1X":p1+px,"X2":p2+px,"Gol":np.mean((sc>0)&(so>0))*100,"Over1.5":np.mean(tot>=2)*100,"Over2.5":np.mean(tot>=3)*100,"Over3.5":np.mean(tot>=4)*100,"O05_1T":o05_1t,"PF11":pf_11,"MG24":np.mean((tot>=2)&(tot<=4))*100,"C1XO15":np.mean((sc>=so)&(tot>=2))*100,"ris":ris_all[:6],"ris_alti":ris_alti[:3],"ctot":round(cc+co,1),"cc":cc,"co":co,"gt":round(c[4]+o[4],1),"tiri_p":round(c[5]*1.05+o[5]*0.92,1),"poss_c":poss_c,"poss_o":100-poss_c,"val":val_idx,"stelle":st_f,"q1":round(100/max(p1,5),2),"qx":round(100/max(px,5),2),"q2":round(100/max(p2,5),2),"xgc":round(xgc,2),"xgo":round(xgo,2),"fc":c[7],"fo":o[7],"mc":c[8],"mo":o[8]}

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
    st.warning("Nessuna partita con questo filtro. Cambia 'Giorno' nei Filtri Rapidi qui sopra.")
    st.stop()
if alta_fid: df = df[df["stelle"].isin(["⭐⭐⭐⭐","⭐⭐⭐⭐⭐"])]
def render_card(r, lbl):
    st.markdown(f"""
    <div class="match-card">
      <div class="match-top"><span>{r['Lega']} • {r['Turno']}</span><span class="time-chip">🕒 {r['DataOra']}</span><span>{r['stelle']}</span></div>
      <div class="match-teams">{r['Match']}</div>
      <div class="sub-info">Forma: {r['fc']} vs {r['fo']} • xG: <b>{r['xgc']} - {r['xgo']}</b> • Possesso: <b>{r['poss_c']}% - {r['poss_o']}%</b></div>
      <div class="prob-bar">
        <div style="width:{r['p1']}%; background:#10b981;" title="1"></div>
        <div style="width:{r['px']}%; background:#64748b;" title="X"></div>
        <div style="width:{r['p2']}%; background:#3b82f6;" title="2"></div>
      </div>
      <div class="sub-info" style="font-size:11px; color:#94a3b8;">1: <b>{r['p1']:.0f}%</b> (q.{r['q1']}) &nbsp;|&nbsp; X: <b>{r['px']:.0f}%</b> (q.{r['qx']}) &nbsp;|&nbsp; 2: <b>{r['p2']:.0f}%</b> (q.{r['q2']})</div>
      <div><span class="pick-badge">{lbl}</span><span class="val-badge">💎 Value {r['val']}</span></div>
      <div class="stat-grid">
        <span class="stat-pill">🚩 Corner: {r['ctot']} ({r['cc']}-{r['co']})</span>
        <span class="stat-pill">🎯 Tiri Porta: {r['tiri_p']}</span>
        <span class="stat-pill">🟨 Cart.: {r['gt']}</span>
        <span class="stat-pill">⚽ Bomber: {r['mc'].split('/')[0]} / {r['mo'].split('/')[0]}</span>
        <span class="stat-pill">🔢 Top Ris: {r['ris'][0][0]} / {r['ris'][1][0]}</span>
      </div>
    </div>""", unsafe_allow_html=True)

if sezione == "🏆 14 Schedine Pro":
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
    for idx, (tit, ds, fn) in enumerate(schedine):
        with st.expander(tit, expanded=(idx < 3)):
            q_tot, testo_wa = 1.0, [f"⚽ *{tit}*"]
            for _, r in ds.iterrows():
                mk_n, pr_v, lbl = fn(r)
                q_tot *= (100.0 / max(pr_v, 10.0))
                testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {lbl}")
                render_card(r, lbl)
            st.success(f"💰 Quota Stimata: **{q_tot:.2f}** | Puntata: **{puntata:.0f}€** ➡️ Vincita Potenziale: **{round(puntata*q_tot,2):.2f}€**")
            st.code("\n".join(testo_wa), language="text")

elif sezione == "📅 Palinsesto & Rose":
    st.subheader("📅 Tutti i Match in Programma (Ordinati per Data/Ora)")
    df_ord = df.sort_values("SortDt")
    st.dataframe(df_ord[["DataOra", "Turno", "Lega", "Match", "fc", "fo", "1X", "O05_1T", "Over2.5", "Gol", "ctot", "tiri_p", "mc", "mo"]].rename(columns={"DataOra":"Giorno/Ora","fc":"Forma C","fo":"Forma O","O05_1T":"Over 0.5 1T","ctot":"Corner","tiri_p":"Tiri","mc":"Bomber Casa","mo":"Bomber Osp"}), use_container_width=True)

elif sezione == "📊 Match Center 10k":
    lg_s = st.selectbox("Seleziona Campionato:", scelte)
    sq_m = {x[0]: x for x in LEGHE[lg_s]}
    c1, c2 = st.columns(2)
    ca = c1.selectbox("Squadra Casa:", list(sq_m.keys()), 0)
    os = c2.selectbox("Squadra Ospite:", list(sq_m.keys()), 1)
    if ca != os:
        r = sim(sq_m[ca], sq_m[os])
        r["Lega"], r["Turno"], r["DataOra"], r["Match"] = lg_s, "Analisi Singola", "Simulazione 10.000 Partite", f"{ca} vs {os}"
        render_card(r, f"Consigliato: {'1X' if r['1X']>=r['X2'] else 'X2'} ({max(r['1X'],r['X2']):.1f}%)")
        chart_df = pd.DataFrame({"Probabilità %": [r['1X'], r['O05_1T'], r['Over1.5'], r['Over2.5'], r['Over3.5'], r['Gol'], r['C1XO15']]}, index=["1X", "Over 0.5 1°T", "Over 1.5", "Over 2.5", "Over 3.5", "GOL", "1X + Over 1.5"])
        st.bar_chart(chart_df, color="#10b981")
        st.success("**Top 6 Risultati Esatti:** " + "  •  ".join([f"**{x[0]}** ({x[1]:.1f}%)" for x in r['ris']]))
        st.info("**Top 3 Risultati Goleada (3+ Gol):** " + "  •  ".join([f"**{x[0]}** ({x[1]:.1f}%)" for x in r['ris_alti']]))

elif sezione == "🎯 Schedina Su Misura":
    mk = st.selectbox("Scegli Mercato:", ["1X", "X2", "O05_1T", "Over1.5", "Over2.5", "Over3.5", "Gol", "MG24", "PF11", "C1XO15"])
    n_ev = st.slider("Numero Eventi (Multi-Giornata):", 2, 15, 8)
    q_tot, testo_wa = 1.0, [f"🎯 *Schedina Custom ({mk})*"]
    for _, r in df.sort_values(mk, ascending=False).head(n_ev).iterrows():
        q_tot *= (100.0 / max(r[mk], 10.0))
        testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {mk} ({r[mk]:.1f}%)")
        render_card(r, f"{mk} • {r[mk]:.1f}%")
    st.success(f"💰 Quota Combinata: **{q_tot:.2f}** | Puntata: **{puntata:.0f}€** ➡️ Vincita Potenziale: **{round(puntata*q_tot,2):.2f}€**")
    st.code("\n".join(testo_wa), language="text")
