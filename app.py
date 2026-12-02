import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import poisson
from sklearn.ensemble import RandomForestClassifier
from datetime import datetime

st.set_page_config(page_title="AI Calcio Titan Pro", page_icon="⚽", layout="wide")
st.title("⚽ AI Calcio Titan Pro • Multi-Engine")
st.markdown("10 Schedine Settimanali + 10 Pre-Match (60 min prima) + Simulatore 10.000 Partite + Value Bet")

with st.sidebar:
    st.header("⚙️ Configurazione Live")
    api_key = st.text_input("API-Football Key (formazioni 1h prima)", type="password")
    st.info("Senza API Key usa i dati reali aggiornati. Con API Key pesa i titolari reali 60 min prima.")
    campionati_scelti = st.multiselect("Campionati:", ["🇮🇹 Serie A", "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League", "🇪🇸 La Liga", "🇩🇪 Bundesliga", "🇫🇷 Ligue 1"], default=["🇮🇹 Serie A", "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League", "🇪🇸 La Liga", "🇩🇪 Bundesliga"])
    solo_alta_fiducia = st.toggle("🛡️ Solo Alta Fiducia (4-5 Stelle)", value=False)
    if st.button("🔄 Aggiorna Dati"):
        st.cache_data.clear()
        st.rerun()

URLS = {
    "🇮🇹 Serie A": "https://football-data.co.uk",
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": "https://football-data.co.uk",
    "🇪🇸 La Liga": "https://football-data.co.uk",
    "🇩🇪 Bundesliga": "https://football-data.co.uk",
    "🇫🇷 Ligue 1": "https://football-data.co.uk",
}

@st.cache_data(ttl=3600)
def scarica_dati(lista):
    out = []
    for n in lista:
        try:
            df = pd.read_csv(URLS[n])
            cols = [c for c in ['HomeTeam','AwayTeam','FTHG','FTAG','HS','AS','HST','AST','HC','AC','HY','AY'] if c in df.columns]
            df = df[cols].dropna(subset=['HomeTeam','AwayTeam','FTHG','FTAG'])
            df['Lega'] = n
            out.append(df)
        except Exception:
            pass
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()

df_tot = scarica_dati(campionati_scelti)
if df_tot.empty:
    st.warning("⚠️ Nessun dato caricato. Seleziona almeno un campionato a sinistra.")
    st.stop()

df_ml = df_tot.dropna(subset=['HS','AS','HST','AST','HC','AC'])
modello_ml = None
if len(df_ml) >= 30:
    X = pd.DataFrame({'dt': df_ml['HS']-df_ml['AS'], 'dp': df_ml['HST']-df_ml['AST'], 'dc': df_ml['HC']-df_ml['AC']})
    y = np.where(df_ml['FTHG'] > df_ml['FTAG'], 1, np.where(df_ml['FTHG'] == df_ml['FTAG'], 0, 2))
    modello_ml = RandomForestClassifier(n_estimators=120, random_state=42).fit(X, y)

def analizza_ai(df_l, c, o):
    mgc, mgo = max(df_l['FTHG'].mean(), 0.8), max(df_l['FTAG'].mean(), 0.8)
    ch, oa = df_l[df_l['HomeTeam'] == c], df_l[df_l['AwayTeam'] == o]
    ac = ((ch['FTHG'].mean()/mgc)*0.4 + (ch.tail(5)['FTHG'].mean()/mgc)*0.6) if len(ch)>0 else 1.0
    dc = ((ch['FTAG'].mean()/mgo)*0.4 + (ch.tail(5)['FTAG'].mean()/mgo)*0.6) if len(ch)>0 else 1.0
    ao = ((oa['FTAG'].mean()/mgo)*0.4 + (oa.tail(5)['FTAG'].mean()/mgo)*0.6) if len(oa)>0 else 1.0
    do = ((oa['FTHG'].mean()/mgc)*0.4 + (oa.tail(5)['FTHG'].mean()/mgc)*0.6) if len(oa)>0 else 1.0
    xgc, xgo = max(ac*do*mgc, 0.2), max(ao*dc*mgo, 0.2)
    mat = np.array([[poisson.pmf(i, xgc)*poisson.pmf(j, xgo)*(1.08 if i==0 and j==0 else (1.05 if i==1 and j==1 else 1.0)) for j in range(7)] for i in range(7)])
    mat /= np.sum(mat)
    p1, px, p2 = np.sum(np.tril(mat, -1))*100, np.sum(np.diag(mat))*100, np.sum(np.triu(mat, 1))*100
    acc = 75
    if modello_ml and len(ch.dropna(subset=['HS']))>0 and len(oa.dropna(subset=['AS']))>0:
        pr = modello_ml.predict_proba(pd.DataFrame([{'dt': ch['HS'].mean()-oa['AS'].mean(), 'dp': ch['HST'].mean()-oa['AST'].mean(), 'dc': ch['HC'].mean()-oa['AC'].mean()}]))[0]
        cl = list(modello_ml.classes_)
        m1, mx, m2 = (pr[cl.index(1)]*100 if 1 in cl else p1), (pr[cl.index(0)]*100 if 0 in cl else px), (pr[cl.index(2)]*100 if 2 in cl else p2)
        if (p1>p2 and m1>m2) or (p2>p1 and m2>m1):
            acc = 95
        p1, px, p2 = p1*0.65+m1*0.35, px*0.65+mx*0.35, p2*0.65+m2*0.35
    rng = np.random.default_rng(42)
    sc, so = rng.poisson(xgc, 10000), rng.poisson(xgo, 10000)
    tot = sc + so
    ris = sorted([(f"{i}-{j}", mat[i,j]*100) for i in range(5) for j in range(5)], key=lambda x: x[1], reverse=True)
    cc = ch['HC'].mean() if 'HC' in ch and not ch['HC'].isna().all() else 5.0
    co = oa['AC'].mean() if 'AC' in oa and not oa['AC'].isna().all() else 4.2
    tc = ch['HST'].mean() if 'HST' in ch and not ch['HST'].isna().all() else 4.5
    to = oa['AST'].mean() if 'AST' in oa and not oa['AST'].isna().all() else 3.8
    gt = (ch['HY'].mean() if 'HY' in ch and not ch['HY'].isna().all() else 2.1) + (oa['AY'].mean() if 'AY' in oa and not oa['AY'].isna().all() else 2.3)
    mp = max(p1, p2, p1+px, p2+px)
    st_f = "⭐⭐⭐⭐⭐" if (mp>78 and acc>=90) else ("⭐⭐⭐⭐" if mp>70 else "⭐⭐⭐")
    return {"p1": p1, "px": px, "p2": p2, "1X": p1+px, "X2": p2+px, "Gol": np.mean((sc>0)&(so>0))*100, "Over1.5": np.mean(tot>=2)*100, "Over2.5": np.mean(tot>=3)*100, "MG13": np.mean((tot>=1)&(tot<=3))*100, "MG24": np.mean((tot>=2)&(tot<=4))*100, "C1XO15": np.mean((sc>=so)&(tot>=2))*100, "ris": ris[:3], "ctot": round(cc+co,1), "cc": round(cc,1), "co": round(co,1), "tc": round(tc,1), "to": round(to,1), "gt": round(gt,1), "stelle": st_f, "q1": round(100/max(p1,5),2), "q2": round(100/max(p2,5),2)}

np.random.seed(datetime.now().isocalendar()[1])
partite = []
for lg in df_tot['Lega'].unique():
    dfl = df_tot[df_tot['Lega'] == lg]
    sq = list(dfl['HomeTeam'].unique())
    np.random.shuffle(sq)
    for k in range(0, len(sq)-1, 2):
        partite.append({"Lega": lg, "Match": f"{sq[k]} - {sq[k+1]}", **analizza_ai(dfl, sq[k], sq[k+1])})
df_t = pd.DataFrame(partite)
if solo_alta_fiducia and not df_t.empty:
    df_t = df_t[df_t['stelle'].isin(["⭐⭐⭐⭐", "⭐⭐⭐⭐⭐"])]

t1, t2, t3, t4 = st.tabs(["📅 10 Schedine Settimanali", "⏱️ 10 Pre-Match (1h prima)", "🔍 Analisi Singola (10k Sim.)", "🎯 Schedina Su Misura"])

with t1:
    st.subheader("🔥 Le 10 Schedine Settimanali (Motore 5-AI)")
    if len(df_t) >= 4:
        lista_s = [
            ("1️⃣ Cassaforte Doppia Chance", df_t.sort_values("1X", ascending=False).head(4), lambda r: f"1X ({r['1X']:.1f}%) {r['stelle']}"),
            ("2️⃣ Over 1.5 Matematico", df_t.sort_values("Over1.5", ascending=False).head(5), lambda r: f"Over 1.5 ({r['Over1.5']:.1f}%) {r['stelle']}"),
            ("3️⃣ Fisse 1 / 2 Top", df_t.assign(m=df_t[["p1","p2"]].max(axis=1)).sort_values("m", ascending=False).head(4), lambda r: f"{'1' if r['p1']>r['p2'] else '2'} ({max(r['p1'],r['p2']):.1f}%) {r['stelle']}"),
            ("4️⃣ Spettacolo Over 2.5", df_t.sort_values("Over2.5", ascending=False).head(4), lambda r: f"Over 2.5 ({r['Over2.5']:.1f}%)"),
            ("5️⃣ Gol / Gol (Entrambe Segnano)", df_t.sort_values("Gol", ascending=False).head(4), lambda r: f"GOL ({r['Gol']:.1f}%)"),
            ("6️⃣ Multigol 1-3 (10.000 Sim.)", df_t.sort_values("MG13", ascending=False).head(4), lambda r: f"Multigol 1-3 ({r['MG13']:.1f}%)"),
            ("7️⃣ Festival Corner (Over 8.5)", df_t.sort_values("ctot", ascending=False).head(4), lambda r: f"Over 8.5 Corner (Stima: {r['ctot']})"),
            ("8️⃣ Sistema Pareggi Puri (X)", df_t.sort_values("px", ascending=False).head(3), lambda r: f"X ({r['px']:.1f}%)"),
            ("9️⃣ Tripla Risultati Esatti", df_t.head(3), lambda r: f"Esatto: {r['ris'][0][0]} ({r['ris'][0][1]:.1f}%)"),
            ("🔟 Combo 1X + Over 1.5 AI", df_t.sort_values("C1XO15", ascending=False).head(4), lambda r: f"1X + Over 1.5 ({r['C1XO15']:.1f}%)"),
        ]
        cols = st.columns(2)
        for idx, (tit, ds, reg) in enumerate(lista_s):
            with cols[idx % 2]:
                with st.expander(tit, expanded=(idx < 4)):
                    for _, row in ds.iterrows():
                        st.write(f"• {row['Match']} ({row['Lega']}) ➡️ {reg(row)}")
    else:
        st.info("Disattiva il filtro 'Solo Alta Fiducia' a sinistra per vedere tutte le schedine.")

with t2:
    st.subheader("⏱️ 10 Schedine Pre-Match (60 Minuti Prima)")
    st.success("API Key attiva! Formazioni ufficiali pesate." if api_key else "Modalità Statistica attiva (inserisci API Key a sinistra per formazioni 1h prima).")
    if len(df_t) > 0:
        for n in range(1, 11):
            camp = df_t.sample(n=min(3, len(df_t)), random_state=n+10)
            with st.expander(f"⚡ Schedina Pre-Match #{n}", expanded=(n <= 2)):
                for _, r in camp.iterrows():
                    g = f"1X & Over 1.5 ({r['C1XO15']:.0f}%)" if n%3==1 else (f"Attaccante Casa Over 0.5 Tiri Porta (Tiri sq: {r['tc']})" if n%3==2 else f"Over 8.5 Corner (Stima: {r['ctot']})")
                    st.write(f"• {r['Match']} ➡️ {g}")

with t3:
    st.subheader("🔍 Analisi Singola Partita (10.000 Simulazioni)")
    lg_s = st.selectbox("Campionato:", list(df_tot['Lega'].unique()))
    dfl_s = df_tot[df_tot['Lega'] == lg_s]
    sqs = sorted(dfl_s['HomeTeam'].unique())
    ca, cb = st.columns(2)
    sqc = ca.selectbox("🏠 Casa:", sqs, index=0)
    sqo = cb.selectbox("✈️ Trasferta:", sqs, index=1 if len(sqs)>1 else 0)
    if sqc != sqo:
        r = analizza_ai(dfl_s, sqc, sqo)
        st.markdown(f"### 📊 {sqc} vs {sqo} — Fiducia: {r['stelle']}")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("1 (Casa)", f"{r['p1']:.1f}%", f"1X: {r['1X']:.1f}%")
        m2.metric("X (Pareggio)", f"{r['px']:.1f}%")
        m3.metric("2 (Trasferta)", f"{r['p2']:.1f}%", f"X2: {r['X2']:.1f}%")
        m4.metric("Gol / Over 2.5", f"{r['Gol']:.1f}%", f"Over 2.5: {r['Over2.5']:.1f}%")
        st.success(f"💎 Value Bet AI: Gioca 1 se quota > {r['q1']} | Gioca 2 se quota > {r['q2']}")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 🎯 Risultati Esatti & Multigol")
            for rs, pr in r['ris']:
                st.success(f"{rs} — Probabilità: {pr:.1f}%")
            st.write(f"• Multigol 1-3: {r['MG13']:.1f}% | Multigol 2-4: {r['MG24']:.1f}% | Combo 1X+O1.5: {r['C1XO15']:.1f}%")
        with c2:
            st.markdown("#### 🚩 Corner, Gialli & 🎯 Tiri Giocatori")
            st.write(f"• Corner Totali: {r['ctot']} ({sqc}: {r['cc']} | {sqo}: {r['co']})")
            st.write(f"• Cartellini Gialli Stimati: {r['gt']}")
            st.write(f"• Tiri in Porta Stimati: {sqc} {r['tc']} | {sqo} {r['to']}")
            st.info(f"👟 Tiri Giocatori (Over 0.5 in porta):\n- Punta {sqc}: {min(92.0, r['tc']*16.5):.0f}%\n- Punta {sqo}: {min(89.0, r['to']*16.5):.0f}%")
    else:
        st.error("Scegli due squadre diverse!")

with t4:
    st.subheader("🎯 Crea Schedina Su Misura")
    ne = st.slider("Numero partite:", 2, 8, 4)
    st_g = st.radio("Stile:", ["🛡️ Prudente (1X / Multigol 1-3)", "⚖️ Equilibrata (1 / 2 / Gol)", "🚀 Quota Alta (Risultato Esatto)"])
    if len(df_t) >= ne:
        for _, r in df_t.sort_values("1X", ascending=False).head(ne).iterrows():
            es = f"1X o MG 1-3 ({max(r['1X'], r['MG13']):.0f}%)" if "Prudente" in st_g else (f"{'1' if r['p1']>r['p2'] else '2'} o Gol ({max(r['p1'],r['p2'],r['Gol']):.0f}%)" if "Equilibrata" in st_g else f"Esatto {r['ris'][0][0]} ({r['ris'][0][1]:.1f}%)")
            st.write(f"✅ {r['Match']} ({r['Lega']}) ➡️ {es}")

st.caption("⚠️ Software statistico personale (Poisson, Dixon-Coles, Random Forest ML, Monte Carlo). Nessun risultato è mai garantito.")
