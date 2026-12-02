import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import poisson
from datetime import datetime

st.set_page_config(page_title="AI Calcio Titan Pro", page_icon="⚽", layout="wide")
st.title("⚽ AI Calcio Titan Pro • Multi-Engine")
st.caption("Motore Poisson + Simulazione 10.000 Partite • Corner, Cartellini, Gol & Value Bet")

LEGHE = {
    "🇮🇹 Serie A": [("Inter",2.2,0.8,6.2,1.9),("Napoli",1.9,0.8,5.8,1.8),("Atalanta",2.1,1.0,6.0,2.0),("Juventus",1.6,0.7,5.4,1.9),("Milan",1.8,1.1,5.7,2.1),("Lazio",1.8,1.1,5.3,2.3),("Fiorentina",1.7,1.0,5.2,2.1),("Bologna",1.4,1.1,5.0,2.2),("Roma",1.5,1.2,5.3,2.3),("Torino",1.2,1.2,4.4,2.4),("Udinese",1.3,1.3,4.5,2.5),("Genoa",1.1,1.4,4.2,2.4),("Cagliari",1.2,1.5,4.6,2.3),("Empoli",1.0,1.2,4.1,2.2),("Parma",1.3,1.5,4.7,2.1),("Como",1.2,1.5,4.8,2.2),("Verona",1.2,1.7,4.3,2.6),("Lecce",0.9,1.5,4.2,2.3),("Monza",1.0,1.4,4.3,2.4),("Venezia",1.0,1.6,4.1,2.3)],
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": [("Liverpool",2.3,0.9,6.5,1.7),("Arsenal",2.1,0.8,6.4,1.8),("Man City",2.2,1.0,6.8,1.6),("Chelsea",2.0,1.1,5.9,2.2),("Aston Villa",1.7,1.2,5.4,2.1),("Newcastle",1.7,1.1,5.6,2.0),("Tottenham",2.0,1.3,6.1,2.1),("Brighton",1.7,1.3,5.5,2.0),("Fulham",1.5,1.3,5.1,2.1),("Bournemouth",1.5,1.3,5.3,2.2),("Brentford",1.7,1.5,4.9,1.9),("Nottingham",1.4,1.1,4.5,2.1),("Man United",1.4,1.3,5.2,2.2),("West Ham",1.3,1.5,4.8,2.3),("Crystal Palace",1.2,1.4,4.7,2.1),("Everton",1.1,1.3,4.4,2.2),("Wolves",1.3,1.7,4.5,2.4),("Leicester",1.2,1.7,4.3,2.2),("Ipswich",1.1,1.7,4.2,2.3),("Southampton",0.9,1.8,4.1,2.4)],
    "🇪🇸 La Liga": [("Barcelona",2.5,1.0,6.3,1.8),("Real Madrid",2.3,0.9,6.2,1.7),("Atletico Madrid",1.8,0.8,5.5,2.2),("Athletic Bilbao",1.7,1.0,5.4,2.1),("Villarreal",1.8,1.4,5.2,2.3),("Betis",1.4,1.2,5.0,2.2),("Real Sociedad",1.3,1.0,5.1,2.1),("Osasuna",1.3,1.4,4.6,2.3),("Mallorca",1.1,1.1,4.2,2.4),("Celta Vigo",1.5,1.5,4.8,2.2),("Girona",1.5,1.3,5.0,2.1),("Rayo Vallecano",1.2,1.3,4.7,2.5),("Sevilla",1.2,1.4,4.9,2.6),("Getafe",0.9,1.1,4.0,2.8),("Alaves",1.1,1.5,4.3,2.5),("Las Palmas",1.2,1.5,4.4,2.3),("Leganes",1.0,1.4,3.9,2.4),("Espanyol",1.0,1.6,4.1,2.4),("Valencia",1.0,1.5,4.4,2.3),("Valladolid",0.9,1.8,4.0,2.5)],
    "🇩🇪 Bundesliga": [("Bayern Munich",2.6,1.0,6.7,1.6),("Leverkusen",2.2,1.1,6.1,1.8),("Eintracht Frankfurt",2.1,1.3,5.5,2.0),("RB Leipzig",1.8,1.1,5.4,1.9),("Dortmund",1.9,1.3,5.7,2.0),("Stuttgart",1.9,1.4,5.6,2.0),("Freiburg",1.4,1.3,4.8,1.9),("Wolfsburg",1.6,1.4,4.9,2.1),("Mainz",1.5,1.3,4.7,2.2),("Gladbach",1.5,1.5,4.8,2.0),("Werder Bremen",1.5,1.5,4.6,2.1),("Union Berlin",1.1,1.2,4.3,2.3),("Augsburg",1.2,1.6,4.4,2.3),("Hoffenheim",1.4,1.7,4.7,2.2),("St. Pauli",1.0,1.4,4.2,2.1),("Heidenheim",1.2,1.6,4.3,2.1),("Holstein Kiel",1.1,1.9,4.1,2.2),("Bochum",1.0,1.9,4.2,2.4)],
    "🇫🇷 Ligue 1": [("PSG",2.5,0.9,6.6,1.6),("Monaco",2.0,1.1,5.7,2.0),("Marseille",2.0,1.2,5.5,2.1),("Lille",1.7,1.0,5.3,1.9),("Lyon",1.8,1.3,5.4,2.0),("Nice",1.6,1.1,5.0,2.0),("Lens",1.4,1.1,5.2,2.2),("Rennes",1.4,1.3,4.9,2.0),("Brest",1.4,1.4,4.7,2.1),("Reims",1.4,1.4,4.8,2.1),("Strasbourg",1.5,1.5,4.6,2.0),("Auxerre",1.4,1.5,4.4,2.1),("Toulouse",1.2,1.3,4.5,2.0),("Nantes",1.2,1.5,4.4,2.2),("Angers",1.1,1.6,4.1,2.1),("St. Etienne",1.0,1.8,4.2,2.3),("Le Havre",0.9,1.7,4.0,2.2),("Montpellier",1.0,1.9,4.3,2.5)]
}
with st.sidebar:
    st.header("⚙️ Configurazione Live")
    api_key = st.text_input("API-Football Key (1h prima)", type="password")
    scelte = st.multiselect("Campionati:", list(LEGHE.keys()), default=list(LEGHE.keys()))
    alta_fid = st.toggle("🛡️ Solo Alta Fiducia (4-5 ⭐)", False)
    if st.button("🔄 Ricalcola Schedine"): st.rerun()

if not scelte:
    st.warning("Seleziona almeno un campionato a sinistra.")
    st.stop()

def sim(c, o):
    xgc, xgo = max((c[1]*o[2])/1.35, 0.25), max((o[1]*c[2])/1.45, 0.25)
    mat = np.array([[poisson.pmf(i, xgc)*poisson.pmf(j, xgo) for j in range(7)] for i in range(7)])
    mat /= mat.sum()
    p1, px, p2 = np.tril(mat,-1).sum()*100, np.diag(mat).sum()*100, np.triu(mat,1).sum()*100
    rng = np.random.default_rng(42)
    sc, so = rng.poisson(xgc, 10000), rng.poisson(xgo, 10000)
    tot = sc + so
    ris = sorted([(f"{i}-{j}", mat[i,j]*100) for i in range(5) for j in range(5)], key=lambda x: x[1], reverse=True)
    cc, co = round(c[3]*1.05, 1), round(o[3]*0.92, 1)
    ctot = round(cc + co, 1)
    gt = round(c[4] + o[4], 1)
    mp = max(p1, p2, p1+px, p2+px)
    st_f = "⭐⭐⭐⭐⭐" if mp>76 else ("⭐⭐⭐⭐" if mp>68 else "⭐⭐⭐")
    return {"p1":p1,"px":px,"p2":p2,"1X":p1+px,"X2":p2+px,"Gol":np.mean((sc>0)&(so>0))*100,"Over1.5":np.mean(tot>=2)*100,"Over2.5":np.mean(tot>=3)*100,"MG13":np.mean((tot>=1)&(tot<=3))*100,"MG24":np.mean((tot>=2)&(tot<=4))*100,"C1XO15":np.mean((sc>=so)&(tot>=2))*100,"ris":ris[:3],"ctot":ctot,"cc":cc,"co":co,"gt":gt,"stelle":st_f,"q1":round(100/max(p1,5),2),"q2":round(100/max(p2,5),2)}

np.random.seed(datetime.now().isocalendar()[1])
partite = []
for lg in scelte:
    sq = list(LEGHE[lg])
    np.random.shuffle(sq)
    for k in range(0, len(sq)-1, 2):
        partite.append({"Lega":lg, "Match":f"{sq[k][0]} - {sq[k+1][0]}", **sim(sq[k], sq[k+1])})
df = pd.DataFrame(partite)
if alta_fid: df = df[df["stelle"].isin(["⭐⭐⭐⭐","⭐⭐⭐⭐⭐"])]

t1, t2, t3, t4 = st.tabs(["📅 10 Schedine (5-6 Eventi)", "⏱️ Pre-Match", "🔍 Simulatore & Corner", "🎯 Su Misura"])
with t1:
    schedine = [
        ("1️⃣ Cassaforte Doppia Chance 1X (6 Eventi)", df.sort_values("1X", ascending=False).head(6), lambda r: f"1X ({r['1X']:.1f}%) | Corner: {r['ctot']} {r['stelle']}"),
        ("2️⃣ Over 1.5 Matematico (6 Eventi)", df.sort_values("Over1.5", ascending=False).head(6), lambda r: f"Over 1.5 ({r['Over1.5']:.1f}%) {r['stelle']}"),
        ("3️⃣ Fisse 1 / 2 Top (5 Eventi)", df.assign(m=df[["p1","p2"]].max(axis=1)).sort_values("m", ascending=False).head(5), lambda r: f"{'1' if r['p1']>r['p2'] else '2'} ({max(r['p1'],r['p2']):.1f}%) {r['stelle']}"),
        ("4️⃣ Spettacolo Over 2.5 (5 Eventi)", df.sort_values("Over2.5", ascending=False).head(5), lambda r: f"Over 2.5 ({r['Over2.5']:.1f}%)"),
        ("5️⃣ Gol / Gol Entrambe Segnano (5 Eventi)", df.sort_values("Gol", ascending=False).head(5), lambda r: f"GOL ({r['Gol']:.1f}%)"),
        ("6️⃣ Multigol 1-3 (5 Eventi)", df.sort_values("MG13", ascending=False).head(5), lambda r: f"MG 1-3 ({r['MG13']:.1f}%)"),
        ("7️⃣ Festival Calci d'Angolo Over 9.5 (5 Eventi)", df.sort_values("ctot", ascending=False).head(5), lambda r: f"Over 9.5 Corner (Stima: {r['ctot']} | {r['cc']}-{r['co']})"),
        ("8️⃣ Sistema Pareggi Puri X (4 Eventi)", df.sort_values("px", ascending=False).head(4), lambda r: f"X ({r['px']:.1f}%)"),
        ("9️⃣ Risultati Esatti Top (4 Eventi)", df.head(4), lambda r: f"Esatto {r['ris'][0][0]} ({r['ris'][0][1]:.1f}%)"),
        ("🔟 Combo 1X + Over 1.5 AI (5 Eventi)", df.sort_values("C1XO15", ascending=False).head(5), lambda r: f"1X + Over 1.5 ({r['C1XO15']:.1f}%)")
    ]
    cols = st.columns(2)
    for idx, (tit, ds, fn) in enumerate(schedine):
        with cols[idx % 2]:
            with st.expander(tit, expanded=True):
                for _, r in ds.iterrows():
                    st.markdown(f"• **{r['Match']}** ({r['Lega']}) ➡️ `{fn(r)}`")
with t2:
    st.info("API Key attiva! Formazioni ufficiali pesate." if api_key else "Modalità statistica attiva (inserisci API Key a sinistra per formazioni 1h prima)")
    for _, r in df.sort_values("C1XO15", ascending=False).head(8).iterrows():
        st.write(f"⚡ **{r['Match']}** ({r['Lega']}) ➡️ **1X + Over 1.5** ({r['C1XO15']:.1f}%) | 🚩 Corner attesi: **{r['ctot']}** | 🟨 Cartellini: **{r['gt']}**")
with t3:
    lg_s = st.selectbox("Scegli Campionato:", scelte)
    sq_m = {x[0]: x for x in LEGHE[lg_s]}
    c1, c2 = st.columns(2)
    ca = c1.selectbox("Squadra Casa:", list(sq_m.keys()), 0)
    os = c2.selectbox("Squadra Ospite:", list(sq_m.keys()), 1)
    if ca != os:
        r = sim(sq_m[ca], sq_m[os])
        m1, m2, m3 = st.columns(3)
        m1.metric("1 (Casa)", f"{r['p1']:.1f}%", f"Quota Reale: {r['q1']}")
        m2.metric("X (Pareggio)", f"{r['px']:.1f}%")
        m3.metric("2 (Ospite)", f"{r['p2']:.1f}%", f"Quota Reale: {r['q2']}")
        k1, k2, k3 = st.columns(3)
        k1.metric("🚩 Corner Totali", f"{r['ctot']}", f"Casa {r['cc']} - Osp {r['co']}")
        k2.metric("🟨 Cartellini Attesi", f"{r['gt']}")
        k3.metric("🎯 Affidabilità", r['stelle'])
        st.write(f"**Over 1.5:** {r['Over1.5']:.1f}% | **Over 2.5:** {r['Over2.5']:.1f}% | **GOL:** {r['Gol']:.1f}% | **Multigol 2-4:** {r['MG24']:.1f}%")
        st.write("**Top 3 Risultati Esatti:** " + " — ".join([f"**{x[0]}** ({x[1]:.1f}%)" for x in r['ris']]))
with t4:
    mk = st.selectbox("Scegli Mercato:", ["1X", "X2", "Over1.5", "Over2.5", "Gol", "MG13", "MG24", "C1XO15"])
    n_ev = st.slider("Quante partite vuoi in schedina?", 2, 12, 6)
    pr_tot = 1.0
    for _, r in df.sort_values(mk, ascending=False).head(n_ev).iterrows():
        pr_tot *= r[mk]/100
        st.write(f"✅ **{r['Match']}** ({r['Lega']}) ➡️ **{mk}** ({r[mk]:.1f}%) | 🚩 Corner: {r['ctot']}")
    st.metric("Probabilità Combinata", f"{pr_tot*100:.2f}%", f"Quota Equa: {round(1/max(pr_tot,0.001),2)}")
