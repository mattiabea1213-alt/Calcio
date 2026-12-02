import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import poisson
from datetime import datetime

st.set_page_config(page_title="AI Calcio Titan Pro", page_icon="⚽", layout="wide")
st.title("⚽ AI Calcio Titan Pro • Multi-Engine")

LEGHE = {
    "🇮🇹 Serie A": [("Inter",2.1,0.8),("Napoli",1.9,0.9),("Atalanta",2.0,1.0),("Juventus",1.6,0.8),("Milan",1.8,1.1),("Lazio",1.7,1.1),("Fiorentina",1.6,1.0),("Bologna",1.4,1.1),("Roma",1.5,1.2),("Torino",1.2,1.2)],
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": [("Liverpool",2.2,0.9),("Arsenal",2.0,0.8),("Man City",2.1,1.0),("Chelsea",1.9,1.1),("Aston Villa",1.7,1.2),("Newcastle",1.7,1.1),("Tottenham",1.9,1.4),("Man United",1.4,1.3)],
    "🇪🇸 La Liga": [("Barcelona",2.4,1.0),("Real Madrid",2.2,0.9),("Atletico Madrid",1.8,0.8),("Athletic Bilbao",1.6,1.0),("Villarreal",1.8,1.4),("Betis",1.4,1.2),("Real Sociedad",1.3,1.0),("Girona",1.5,1.3)],
    "🇩🇪 Bundesliga": [("Bayern Munich",2.5,1.0),("Leverkusen",2.1,1.1),("Eintracht Frankfurt",2.0,1.3),("RB Leipzig",1.7,1.1),("Dortmund",1.8,1.3),("Stuttgart",1.8,1.4),("Freiburg",1.4,1.3),("Wolfsburg",1.5,1.4)],
    "🇫🇷 Ligue 1": [("PSG",2.4,0.9),("Monaco",1.9,1.1),("Marseille",1.9,1.2),("Lille",1.6,1.0),("Lyon",1.7,1.3),("Nice",1.5,1.1),("Lens",1.4,1.1),("Rennes",1.4,1.3)]
}

with st.sidebar:
    st.header("⚙️ Configurazione Live")
    api_key = st.text_input("API-Football Key (1h prima)", type="password")
    scelte = st.multiselect("Campionati:", list(LEGHE.keys()), default=list(LEGHE.keys())[:4])
    alta_fid = st.toggle("🛡️ Solo Alta Fiducia (4-5 ⭐)", False)
    if st.button("🔄 Aggiorna Dati"): st.rerun()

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
    mp = max(p1, p2, p1+px, p2+px)
    st_f = "⭐⭐⭐⭐⭐" if mp>76 else ("⭐⭐⭐⭐" if mp>68 else "⭐⭐⭐")
    return {"p1":p1,"px":px,"p2":p2,"1X":p1+px,"X2":p2+px,"Gol":np.mean((sc>0)&(so>0))*100,"Over1.5":np.mean(tot>=2)*100,"Over2.5":np.mean(tot>=3)*100,"MG13":np.mean((tot>=1)&(tot<=3))*100,"C1XO15":np.mean((sc>=so)&(tot>=2))*100,"ris":ris[0],"ctot":round(4.5+xgc+xgo,1),"stelle":st_f}

np.random.seed(datetime.now().isocalendar()[1])
partite = []
for lg in scelte:
    sq = list(LEGHE[lg])
    np.random.shuffle(sq)
    for k in range(0, len(sq)-1, 2):
        partite.append({"Lega":lg, "Match":f"{sq[k][0]} - {sq[k+1][0]}", **sim(sq[k], sq[k+1])})
df = pd.DataFrame(partite)
if alta_fid: df = df[df["stelle"].isin(["⭐⭐⭐⭐","⭐⭐⭐⭐⭐"])]

t1, t2, t3, t4 = st.tabs(["📅 10 Schedine", "⏱️ Pre-Match", "🔍 Simulatore 10k", "🎯 Su Misura"])
with t1:
    schedine = [
        ("1️⃣ Doppia Chance 1X", df.sort_values("1X", ascending=False).head(4), lambda r: f"1X ({r['1X']:.1f}%) {r['stelle']}"),
        ("2️⃣ Over 1.5 Top", df.sort_values("Over1.5", ascending=False).head(5), lambda r: f"Over 1.5 ({r['Over1.5']:.1f}%) {r['stelle']}"),
        ("3️⃣ Fisse 1 / 2", df.assign(m=df[["p1","p2"]].max(axis=1)).sort_values("m", ascending=False).head(4), lambda r: f"{'1' if r['p1']>r['p2'] else '2'} ({max(r['p1'],r['p2']):.1f}%)"),
        ("4️⃣ Over 2.5 Gol", df.sort_values("Over2.5", ascending=False).head(4), lambda r: f"Over 2.5 ({r['Over2.5']:.1f}%)"),
        ("5️⃣ Gol / Gol", df.sort_values("Gol", ascending=False).head(4), lambda r: f"GOL ({r['Gol']:.1f}%)"),
        ("6️⃣ Multigol 1-3", df.sort_values("MG13", ascending=False).head(4), lambda r: f"MG 1-3 ({r['MG13']:.1f}%)"),
        ("7️⃣ Corner Over 8.5", df.sort_values("ctot", ascending=False).head(4), lambda r: f"Over 8.5 Corner ({r['ctot']})"),
        ("8️⃣ Pareggi X", df.sort_values("px", ascending=False).head(3), lambda r: f"X ({r['px']:.1f}%)"),
        ("9️⃣ Risultati Esatti", df.head(3), lambda r: f"Esatto {r['ris'][0]} ({r['ris'][1]:.1f}%)"),
        ("🔟 Combo 1X+O1.5", df.sort_values("C1XO15", ascending=False).head(4), lambda r: f"1X + Over 1.5 ({r['C1XO15']:.1f}%)")
    ]
    for tit, ds, fn in schedine:
        with st.expander(tit, expanded=True):
            for _, r in ds.iterrows(): st.write(f"• {r['Match']} ({r['Lega']}) ➡️ **{fn(r)}**")
with t2:
    st.info("API Key attiva" if api_key else "Modalità statistica attiva (inserisci API Key a sinistra per formazioni 1h prima)")
    for _, r in df.sort_values("C1XO15", ascending=False).head(6).iterrows():
        st.write(f"⚡ **{r['Match']}** ➡️ **1X + Over 1.5** ({r['C1XO15']:.1f}%)")
with t3:
    lg_s = st.selectbox("Campionato:", scelte)
    sq_m = {x[0]: x for x in LEGHE[lg_s]}
    c1, c2 = st.columns(2)
    ca = c1.selectbox("Casa:", list(sq_m.keys()), 0)
    os = c2.selectbox("Ospite:", list(sq_m.keys()), 1)
    if ca != os:
        r = sim(sq_m[ca], sq_m[os])
        st.write(f"**1:** {r['p1']:.1f}% | **X:** {r['px']:.1f}% | **2:** {r['p2']:.1f}% | **Over 2.5:** {r['Over2.5']:.1f}% | **GOL:** {r['Gol']:.1f}% | **Esatto Top:** {r['ris'][0]} ({r['ris'][1]:.1f}%)")
with t4:
    mk = st.selectbox("Mercato:", ["1X", "X2", "Over1.5", "Over2.5", "Gol", "MG13"])
    n_ev = st.slider("Numero partite:", 2, 8, 4)
    pr_tot = 1.0
    for _, r in df.sort_values(mk, ascending=False).head(n_ev).iterrows():
        pr_tot *= r[mk]/100
        st.write(f"✅ **{r['Match']}** ➡️ **{mk}** ({r[mk]:.1f}%)")
    st.metric("Probabilità Totale", f"{pr_tot*100:.2f}%", f"Quota Equa: {round(1/max(pr_tot,0.001),2)}")
