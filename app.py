import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import poisson
from datetime import datetime, timedelta

ICONA_SVG = "data:image/svg+xml,%3Csvg xmlns='http://w3.org' viewBox='0 0 512 512'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%23065f46'/%3E%3Cstop offset='100%25' stop-color='%23020617'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='512' height='512' rx='110' fill='url(%23g)' stroke='%2310b981' stroke-width='20'/%3E%3Ctext x='256' y='275' font-size='170' text-anchor='middle'%3E%E2%9A%BD%3C/text%3E%3Ctext x='256' y='415' font-family='Arial,sans-serif' font-weight='900' font-size='56' fill='%23fbbf24' text-anchor='middle' letter-spacing='3'%3ETITAN PRO%3C/text%3E%3C/svg%3E"

st.set_page_config(page_title="Titan Calcio Pro", page_icon=ICONA_SVG, layout="wide")

st.markdown(f"""
<link rel="apple-touch-icon" href="{ICONA_SVG}">
<link rel="icon" type="image/svg+xml" href="{ICONA_SVG}">
<style>
.stApp {{ background-color: #060a12; color: #ffffff; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.hero-box {{ background: linear-gradient(135deg, #0f172a 0%, #065f46 100%); padding: 18px; border-radius: 16px; border: 2px solid #10b981; margin-bottom: 14px; }}
.hero-title {{ font-size: 24px; font-weight: 900; color: #ffffff; margin: 0; }}
.hero-sub {{ font-size: 13px; color: #d1fae5; margin-top: 4px; }}
.match-card {{ background-color: #111827; border: 1.5px solid #334155; border-radius: 14px; padding: 16px; margin-bottom: 14px; }}
.match-top {{ display: flex; justify-content: space-between; align-items: center; font-size: 13px; color: #cbd5e1; margin-bottom: 6px; font-weight: 600; }}
.time-chip {{ background: #f59e0b; color: #000000; padding: 3px 9px; border-radius: 6px; font-weight: 800; font-size: 12px; }}
.match-teams {{ font-size: 19px; font-weight: 900; color: #ffffff; margin: 6px 0; }}
.sub-info {{ font-size: 13px; color: #e2e8f0; margin-bottom: 8px; line-height: 1.5; }}
.prob-bar {{ display: flex; height: 10px; border-radius: 6px; overflow: hidden; margin: 8px 0; background: #1e293b; }}
.pick-badge {{ display: inline-block; background: #10b981; color: #022c22; padding: 6px 12px; border-radius: 8px; font-weight: 900; font-size: 14px; margin-bottom: 6px; }}
.corner-badge {{ display: inline-block; background: #1e3a8a; color: #93c5fd; border: 1px solid #3b82f6; padding: 5px 10px; border-radius: 8px; font-weight: 800; font-size: 13px; margin-left: 6px; margin-bottom: 6px; }}
.card-badge {{ display: inline-block; background: #78350f; color: #fde68a; border: 1px solid #f59e0b; padding: 5px 10px; border-radius: 8px; font-weight: 800; font-size: 13px; margin-bottom: 8px; }}
.shooter-box {{ background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.45); border-radius: 8px; padding: 9px 11px; font-size: 13px; color: #fde68a; margin-top: 6px; line-height: 1.6; }}
.stat-row {{ background: #1e293b; border-radius: 8px; padding: 10px; font-size: 13px; color: #f1f5f9; margin-top: 6px; line-height: 1.6; }}
.stButton > button {{ width: 100%; border-radius: 12px; font-weight: 800; font-size: 15px; padding: 10px 6px; border: 1.5px solid #10b981; }}
</style>
<div class="hero-box">
  <div class="hero-title">⚽ TITAN CALCIO PRO • 2026/27</div>
  <div class="hero-sub">8 Competizioni • 16 Schedine • Tiratori & Marcatori • Angoli & Cartellini Over/Under • Rose 2026/27</div>
</div>
""", unsafe_allow_html=True)
LEGHE = {
    "🇮🇹 Serie A": [("Inter",2.1,0.8,6.4,2.1,6.2,59,"🟢🟢🟡🟢🟢","Lautaro, Thuram, Dimarco"),("Napoli",1.9,0.8,6.0,1.9,5.7,57,"🟢🟢🟢🔴🟢","Hojlund, McTominay, Neres"),("Atalanta",2.1,1.0,6.2,2.1,6.4,56,"🟢🟢🟢🟢🟡","Lookman, Scamacca, De Ketelaere"),("Juventus",1.7,0.7,5.6,2.0,5.1,58,"🟡🟢🟢🟢🟡","David, Yildiz, Koopmeiners"),("Milan",1.9,1.1,5.9,2.2,5.8,56,"🟢🔴🟢🟡🟢","Gimenez, Leao, Pulisic"),("Lazio",1.8,1.1,5.4,2.5,5.3,53,"🟢🟢🔴🟢🟢","Castellanos, Zaccagni, Dia"),("Fiorentina",1.7,1.0,5.3,2.2,5.1,54,"🟢🟢🟢🟡🔴","Kean, Gudmundsson, Colpani"),("Bologna",1.5,1.1,5.1,2.3,4.7,55,"🟡🟢🟡🟢🔴","Castro, Orsolini, Ndoye"),("Roma",1.6,1.1,5.5,2.4,5.1,54,"🔴🟡🟢🟢🟢","Dovbyk, Soule, Dybala"),("Torino",1.2,1.2,4.1,2.5,4.0,48,"🔴🔴🟡🟢🔴","Adams, Zapata, Vlasic"),("Udinese",1.3,1.3,4.2,2.6,4.1,46,"🟢🔴🔴🟡🟢","Lucca, Thauvin, Brenner"),("Genoa",1.1,1.4,3.8,2.5,3.8,45,"🟡🔴🟢🟡🔴","Pinamonti, Vitinha, Messias"),("Cagliari",1.2,1.5,4.3,2.4,4.2,44,"🔴🟡🔴🟢🟡","Piccoli, Luvumbo, Gaetano"),("Como",1.4,1.5,4.8,2.3,4.6,53,"🟡🟡🟢🟢🔴","Nico Paz, Cutrone, Strefezza"),("Parma",1.4,1.5,4.5,2.2,4.5,47,"🟡🟢🔴🟡🔴","Bonny, Man, Bernabe"),("Sassuolo",1.3,1.5,4.4,2.3,4.4,50,"🟢🟡🔴🟢🟡","Berardi, Lauriente, Pinamonti"),("Pisa",1.1,1.5,3.9,2.4,3.9,45,"🟡🔴🟡🟢🔴","Tramoni, Lind, Moreo"),("Cremonese",1.0,1.6,3.8,2.5,3.8,46,"🔴🟡🔴🔴🟢","Vazquez, Bonazzoli, Johnsen"),("Verona",1.2,1.7,4.0,2.8,4.0,43,"🔴🟢🔴🔴🟡","Tengstedt, Suslov, Mosquera"),("Lecce",0.9,1.6,3.7,2.4,3.6,44,"🔴🔴🟡🔴🟢","Krstovic, Banda, Pierotti")],
    "🏆 Champions League": [("Real Madrid",2.3,0.9,6.5,1.8,6.9,60,"🟢🟢🔴🟢🟢","Mbappe, Vinicius, Bellingham"),("Liverpool",2.3,0.9,6.7,1.8,6.8,60,"🟢🟢🟢🟡🟢","Salah, Isak, Diaz"),("Bayern Munich",2.4,1.0,6.9,1.7,7.3,63,"🟢🟢🟢🟢🟡","Kane, Musiala, Olise"),("Barcelona",2.3,1.0,6.5,1.9,7.0,63,"🟢🟢🟢🔴🟢","Yamal, Lewandowski, Raphinha"),("Man City",2.2,1.0,6.9,1.7,6.8,64,"🟢🟢🔴🟢🟡","Haaland, Foden, Savinho"),("Inter",2.0,0.8,6.3,2.0,6.1,57,"🟢🟢🟡🟢🟢","Lautaro, Thuram, Calhanoglu"),("Arsenal",2.1,0.8,6.5,1.9,6.2,59,"🟢🟡🟢🟢🟢","Saka, Gyokeres, Odegaard"),("PSG",2.2,1.0,6.7,1.7,7.0,63,"🟢🟢🟢🟢🟡","Barcola, Dembele, Doue"),("Leverkusen",2.0,1.1,6.2,1.9,6.3,58,"🟡🟢🟡🟢🟢","Wirtz, Boniface, Frimpong"),("Atletico Madrid",1.8,0.8,5.4,2.4,5.4,51,"🟢🟢🟢🟡🟢","Alvarez, Griezmann, Sorloth"),("Atalanta",2.0,1.1,6.1,2.1,6.2,55,"🟢🟢🟢🟢🟡","Lookman, Scamacca, Ederson"),("Juventus",1.6,0.8,5.3,2.0,5.0,56,"🟡🟢🟢🟢🟡","David, Yildiz, Conceicao"),("Dortmund",1.9,1.3,5.8,2.1,5.8,55,"🟢🔴🟢🔴🟢","Guirassy, Gittens, Brandt"),("Milan",1.8,1.2,5.7,2.2,5.7,55,"🟢🔴🟢🟡🟢","Gimenez, Leao, Reijnders"),("Sporting CP",1.8,1.2,5.5,2.1,5.5,56,"🟢🟢🟡🟢🟢","Harder, Trincao, Quenda"),("Benfica",1.7,1.2,5.6,2.2,5.4,56,"🟢🟡🟢🔴🟢","Pavlidis, Akturkoglu, Kokcu")],
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": [("Liverpool",2.3,0.9,6.7,1.7,6.8,61,"🟢🟢🟢🟡🟢","Salah, Isak, Diaz"),("Arsenal",2.1,0.8,6.6,1.8,6.3,60,"🟢🟡🟢🟢🟢","Saka, Gyokeres, Martinelli"),("Man City",2.2,1.0,7.0,1.6,6.9,65,"🟢🟢🔴🟢🟡","Haaland, Foden, Marmoush"),("Chelsea",2.0,1.1,6.0,2.3,6.0,58,"🟢🟡🟢🟢🔴","Palmer, Jackson, Neto"),("Aston Villa",1.8,1.2,5.4,2.1,5.1,53,"🟢🔴🟡🟢🟡","Watkins, Rogers, Duran"),("Newcastle",1.8,1.1,5.7,2.0,5.3,52,"🟢🟡🔴🟢🟢","Gordon, Barnes, Bruno G."),("Tottenham",2.0,1.4,6.3,2.2,6.2,57,"🟢🔴🟢🟢🔴","Solanke, Son, Kulusevski"),("Brighton",1.8,1.4,5.5,2.0,5.4,56,"🟡🟢🔴🟢🟡","Joao Pedro, Mitoma, Welbeck"),("Fulham",1.6,1.3,5.0,2.1,4.8,51,"🟢🟡🟢🔴🟡","Muniz, Iwobi, Smith Rowe"),("Bournemouth",1.6,1.4,5.3,2.3,5.0,49,"🟢🔴🟢🟡🟢","Evanilson, Semenyo, Kluivert"),("Brentford",1.7,1.5,4.9,1.9,5.2,47,"🟢🔴🟢🔴🟢","Mbeumo, Wissa, Schade"),("Nottingham",1.5,1.1,4.3,2.1,4.4,43,"🟢🟢🟡🔴🟢","Wood, Gibbs-White, Elanga"),("Man United",1.6,1.3,5.3,2.3,5.1,54,"🟡🔴🟢🟢🟢","Hojlund, Fernandes, Amad"),("West Ham",1.4,1.5,4.7,2.4,4.5,48,"🔴🟢🟡🔴🟢","Bowen, Kudus, Paqueta"),("Crystal Palace",1.3,1.4,4.6,2.1,4.3,47,"🔴🟡🟢🔴🟡","Mateta, Eze, Sarr"),("Everton",1.1,1.3,4.1,2.2,3.9,42,"🟡🟡🔴🟢🟡","Ndiaye, McNeil, Beto"),("Wolves",1.4,1.7,4.4,2.5,4.4,46,"🔴🔴🟡🟢🟢","Cunha, Larsen, Ait-Nouri"),("Leeds",1.3,1.5,4.6,2.2,4.5,52,"🟢🟡🔴🟢🟡","Piroe, Gnonto, James"),("Burnley",1.1,1.5,4.2,2.1,4.1,51,"🟡🔴🟡🟢🔴","Foster, Koleosho, Brownhill"),("Sunderland",1.1,1.6,4.0,2.4,4.0,47,"🔴🟢🔴🟡🟢","J. Bellingham, Isidor, Rigg")],
    "🇪🇸 La Liga": [("Barcelona",2.4,1.0,6.5,1.9,7.1,64,"🟢🟢🟢🔴🟢","Yamal, Lewandowski, Raphinha"),("Real Madrid",2.3,0.9,6.5,1.8,6.9,61,"🟢🟢🔴🟢🟢","Mbappe, Vinicius, Rodrygo"),("Atletico Madrid",1.9,0.8,5.4,2.4,5.4,52,"🟢🟢🟢🟡🟢","Alvarez, Griezmann, Sorloth"),("Athletic Bilbao",1.7,1.0,5.4,2.2,5.0,51,"🟢🟡🟢🟢🟡","N. Williams, Sancet, I. Williams"),("Villarreal",1.9,1.4,5.2,2.4,5.4,52,"🟢🟡🟢🔴🟢","Baena, Ayoze, Barry"),("Betis",1.5,1.2,4.9,2.3,4.7,53,"🟡🟢🟡🔴🟢","Lo Celso, Isco, Roque"),("Real Sociedad",1.4,1.0,5.0,2.2,4.5,56,"🟢🔴🟢🟡🟢","Oyarzabal, Kubo, Sucic"),("Osasuna",1.4,1.5,4.5,2.4,4.3,47,"🟢🟡🔴🟢🟡","Budimir, Zaragoza, Oroz"),("Mallorca",1.2,1.1,4.0,2.5,3.8,44,"🟡🟢🔴🟡🟢","Muriqi, Darder, Larin"),("Celta Vigo",1.5,1.5,4.8,2.3,4.8,51,"🟢🔴🟡🟢🔴","Aspas, Iglesias, Swedberg"),("Girona",1.6,1.4,5.0,2.2,4.9,55,"🔴🟢🟢🟡🔴","Abel Ruiz, Tsygankov, Danjuma"),("Rayo Vallecano",1.3,1.3,4.6,2.6,4.2,49,"🟡🟢🔴🟡🔴","Isi Palazon, Camello, De Frutos"),("Sevilla",1.3,1.5,4.8,2.7,4.3,51,"🔴🟡🟢🔴🟡","Lukebakio, Romero, Ejuke"),("Getafe",0.9,1.1,3.7,3.0,3.4,40,"🟡🔴🟡🔴🟡","Mayoral, Uche, Milla"),("Alaves",1.2,1.5,4.1,2.6,4.0,44,"🔴🔴🟢🔴🟡","Carlos Vicente, Kike, Guridi"),("Levante",1.1,1.5,4.2,2.4,4.1,48,"🟢🟡🔴🟢🔴","Morales, Bruge, Alvarez"),("Elche",1.0,1.5,4.0,2.4,3.9,49,"🟡🔴🟡🟢🔴","Mourad, Nico, Febas"),("Oviedo",1.0,1.6,3.9,2.5,3.8,46,"🔴🟡🔴🟢🟡","Alemao, Chaira, Cazorla"),("Espanyol",1.0,1.6,3.9,2.5,3.7,45,"🔴🔴🟢🔴🔴","Puado, Veliz, Kral"),("Valencia",1.1,1.5,4.3,2.4,4.0,48,"🔴🟡🔴🔴🟢","Hugo Duro, Rioja, Guerra")],
    "🇩🇪 Bundesliga": [("Bayern Munich",2.6,1.0,6.9,1.6,7.5,65,"🟢🟢🟢🟢🟡","Kane, Musiala, Olise"),("Leverkusen",2.2,1.1,6.3,1.8,6.5,60,"🟡🟢🟡🟢🟢","Wirtz, Boniface, Schick"),("Eintracht Frankfurt",2.1,1.4,5.7,2.0,6.1,52,"🟢🟡🟢🟢🟢","Ekitike, Marmoush, Larsson"),("RB Leipzig",1.9,1.1,5.6,1.9,5.6,55,"🟢🟢🔴🟡🔴","Sesko, Openda, Simons"),("Dortmund",2.0,1.4,5.9,2.0,5.9,57,"🟢🔴🟢🔴🟢","Guirassy, Gittens, Beier"),("Stuttgart",2.0,1.4,5.8,2.0,5.8,56,"🟢🟡🔴🟢🟡","Undav, Demirovic, Millot"),("Freiburg",1.5,1.3,4.7,1.9,4.6,49,"🟢🔴🟡🟡🟢","Grifo, Doan, Kleindienst"),("Wolfsburg",1.6,1.5,4.8,2.1,4.9,48,"🟡🟢🟡🟢🟢","Amoura, Wind, Tomas"),("Mainz",1.5,1.4,4.6,2.2,4.7,47,"🟡🟢🔴🟢🟢","Burkardt, Nebel, Lee"),("Gladbach",1.6,1.5,4.8,2.0,4.8,50,"🟢🟡🟢🔴🟢","Kleindienst, Plea, Hack"),("Werder Bremen",1.6,1.5,4.6,2.1,4.7,49,"🟡🟢🔴🟡🟢","Ducksch, Stage, Schmid"),("Union Berlin",1.1,1.2,4.0,2.3,3.9,43,"🟡🔴🟡🔴🔴","Hollerbach, Vertessen, Skov"),("Augsburg",1.3,1.6,4.2,2.4,4.2,45,"🔴🟢🟡🔴🟢","Tietz, Claude-Maurice, Vargas"),("Hoffenheim",1.5,1.7,4.7,2.2,4.6,48,"🔴🟡🔴🟢🔴","Kramaric, Hlozek, Bischof"),("St. Pauli",1.0,1.5,4.0,2.1,3.7,46,"🔴🟢🔴🔴🟢","Eggestein, Guilavogui, Saad"),("Heidenheim",1.3,1.6,4.2,2.1,4.1,45,"🟡🔴🔴🔴🔴","Wanner, Pieringer, Scienza"),("Koln",1.2,1.5,4.4,2.2,4.2,50,"🟢🟡🔴🟢🔴","Downs, Maina, Ljubicic"),("Hamburger SV",1.2,1.6,4.5,2.3,4.3,51,"🟡🟢🔴🟡🟢","Glatzel, Selke, Dompe")],
    "🇫🇷 Ligue 1": [("PSG",2.5,0.9,6.8,1.6,7.3,66,"🟢🟢🟢🟢🟡","Barcola, Dembele, Kvara"),("Monaco",2.0,1.1,5.9,2.0,5.9,56,"🟢🔴🔴🟢🟢","Ben Seghir, Embolo, Akliouche"),("Marseille",1.9,1.2,5.7,2.2,5.7,57,"🟢🔴🟢🔴🟢","Greenwood, Wahi, Rabiot"),("Lille",1.7,1.0,5.4,1.9,5.1,54,"🟢🟡🟡🟢🟡","Zhegrova, Fernandez, Haraldsson"),("Lyon",1.9,1.4,5.6,2.0,5.5,55,"🟡🟢🟡🟢🟢","Mikautadze, Lacazette, Cherki"),("Nice",1.6,1.1,4.9,2.0,4.9,51,"🟡🟢🟡🟢🔴","Guessand, Moffi, Boga"),("Lens",1.5,1.1,5.1,2.2,4.7,52,"🟢🔴🔴🟢🟡","Nzola, Sotoca, Fulgini"),("Rennes",1.5,1.4,4.8,2.0,4.6,51,"🔴🔴🔴🟢🔴","Kalimuendo, Gouiri, Blas"),("Brest",1.5,1.5,4.6,2.1,4.5,48,"🟢🔴🔴🟢🔴","Ajorque, Del Castillo, Camara"),("Reims",1.5,1.5,4.7,2.1,4.5,49,"🟢🔴🔴🟡🔴","Nakamura, Ito, Diakite"),("Strasbourg",1.6,1.5,4.6,2.0,4.7,50,"🟢🔴🔴🔴🟡","Emegha, Andrey Santos, Nanasi"),("Auxerre",1.4,1.5,4.3,2.1,4.4,46,"🟢🟢🟢🟡🔴","Traore, Sinayoko, Perrin"),("Toulouse",1.3,1.4,4.4,2.0,4.2,47,"🟢🟢🟢🔴🟢","King, Aboukhlal, Gboho"),("Nantes",1.3,1.5,4.2,2.2,4.1,45,"🔴🔴🔴🟡🔴","Simon, Abline, Mohamed"),("Angers",1.1,1.6,3.9,2.1,3.8,44,"🟡🟢🟢🔴🔴","Niane, Abdelli, El Melali"),("Lorient",1.1,1.5,4.1,2.2,4.0,47,"🟢🟡🔴🟢🔴","Bamba, Ponceau, Tosin"),("Paris FC",1.1,1.6,4.0,2.2,3.9,46,"🟡🔴🟡🟢🔴","Krasso, Kebbal, Lopez"),("Metz",1.0,1.7,3.9,2.3,3.8,44,"🔴🟡🔴🔴🟢","Sabaly, Hein, Jallow")],
    "🇮🇹 Serie B": [("Palermo",1.7,1.0,5.3,2.3,4.9,55,"🟢🟢🟡🟢🟡","Brunori, Pohjanpalo, Le Douaron"),("Spezia",1.6,0.9,5.1,2.2,4.7,53,"🟢🟡🟢🟢🔴","P. Esposito, Soleri, Salvatore E."),("Sampdoria",1.6,1.1,5.2,2.4,4.8,54,"🟢🔴🟢🟡🟢","Coda, Tutino, Pedrola"),("Venezia",1.7,1.1,5.0,2.3,4.8,54,"🟢🟢🔴🟢🟡","Gytkjaer, Oristanio, Busio"),("Monza",1.6,1.1,4.9,2.3,4.7,53,"🟡🟢🟡🟢🔴","Mota, Petagna, Caprari"),("Empoli",1.5,1.0,4.8,2.2,4.5,52,"🟢🟡🟢🟡🟢","Pellegri, Solbakken, Fazzini"),("Bari",1.4,1.1,4.6,2.5,4.3,50,"🟡🟢🔴🟡🟢","Lasagna, Novakovich, Sibilli"),("Modena",1.4,1.2,4.5,2.4,4.2,49,"🟢🔴🟡🟢🔴","Mendes, Caso, Palumbo"),("Brescia",1.3,1.3,4.4,2.5,4.1,48,"🟡🔴🟢🟡🔴","Borrelli, Moncini, Galazzi"),("Catanzaro",1.5,1.4,4.7,2.4,4.4,52,"🟢🟡🔴🟢🟡","Iemmello, Biasci, Pompetti"),("Cesena",1.5,1.4,4.6,2.3,4.3,49,"🟢🔴🟢🔴🟡","Shpendi, Kargbo, Berti"),("Juve Stabia",1.3,1.2,4.2,2.6,4.0,47,"🟡🟢🟡🔴🟢","Adorante, Candellone, Maistro"),("Reggiana",1.2,1.3,4.1,2.5,3.9,46,"🔴🟡🟢🟡🔴","Gondo, Vergara, Portanova"),("Sudtirol",1.1,1.3,3.9,2.5,3.8,44,"🟡🔴🟡🔴🟢","Odogwu, Casiraghi, Rover")],

if "menu" not in st.session_state:
    st.session_state.menu = "schedine"

m1, m2 = st.columns(2)
if m1.button("🏆 16 Schedine Pro", type="primary" if st.session_state.menu=="schedine" else "secondary"):
    st.session_state.menu = "schedine"
    st.rerun()
if m2.button("📅 Palinsesto Completo", type="primary" if st.session_state.menu=="palinsesto" else "secondary"):
    st.session_state.menu = "palinsesto"
    st.rerun()
m3, m4 = st.columns(2)
if m3.button("📊 Analisi Singola 10k", type="primary" if st.session_state.menu=="analisi" else "secondary"):
    st.session_state.menu = "analisi"
    st.rerun()
if m4.button("🎯 Schedina Su Misura", type="primary" if st.session_state.menu=="custom" else "secondary"):
    st.session_state.menu = "custom"
    st.rerun()
def render_card(r, lbl):
    st.markdown(f"""
    <div class="match-card">
      <div class="match-top"><span>{r['Lega']} • {r['Turno']}</span><span class="time-chip">🕒 {r['DataOra']}</span><span>{r['stelle']}</span></div>
      <div class="match-teams">{r['Match']}</div>
      <div class="sub-info">Forma: {r['fc']} vs {r['fo']} &nbsp;|&nbsp; xG: <b>{r['xgc']} - {r['xgo']}</b> &nbsp;|&nbsp; Possesso: <b>{r['poss_c']}% - {r['poss_o']}%</b></div>
      <div class="prob-bar"><div style="width:{r['p1']}%; background:#10b981;"></div><div style="width:{r['px']}%; background:#64748b;"></div><div style="width:{r['p2']}%; background:#3b82f6;"></div></div>
      <div class="sub-info" style="font-size:12px; color:#cbd5e1;">1: <b>{r['p1']:.0f}%</b> (q.{r['q1']}) &nbsp;•&nbsp; X: <b>{r['px']:.0f}%</b> (q.{r['qx']}) &nbsp;•&nbsp; 2: <b>{r['p2']:.0f}%</b> (q.{r['q2']})</div>
      <div><span class="pick-badge">✅ {lbl}</span><span class="corner-badge">📐 {r['cpick']}</span><span class="card-badge">🟨 {r['kpick']}</span></div>
      <div class="shooter-box">🎯 <b>Tiratori in Porta (Over 0.5 SOT):</b><br>Casa: {r['tiratori']}<br>⚽ <b>Marcatore Più Probabile:</b> {r['goal_pick']}</div>
      <div class="stat-row">📐 <b>Stima Angoli:</b> {r['ctot']} (Casa {r['cc']} - Osp {r['co']}) &nbsp;|&nbsp; 🎯 <b>Tiri Specchio Match:</b> {r['tiri_p']}<br>🔢 <b>Risultati Top:</b> {r['ris'][0][0]} / {r['ris'][1][0]} / {r['ris'][2][0]}</div>
    </div>""", unsafe_allow_html=True)

if st.session_state.menu == "schedine":
    schedine = [
        ("1️⃣ Cassaforte Multi-Giornata 1X (7 Eventi)", df.sort_values("1X", ascending=False).head(7), lambda r: ("1X", r['1X'], f"1X • {r['1X']:.1f}%")),
        ("2️⃣ Over 1.5 Multi-Turno (7 Eventi)", df.sort_values("Over1.5", ascending=False).head(7), lambda r: ("Over 1.5", r['Over1.5'], f"Over 1.5 • {r['Over1.5']:.1f}%")),
        ("3️⃣ Speciale Tiratori in Porta Over 0.5 SOT (6 Eventi)", df.sort_values("sot_prob", ascending=False).head(6), lambda r: ("Tiro in Porta", r['sot_prob'], r['sot_pick'])),
        ("4️⃣ Speciale Marcatori Anytime Goalscorer (5 Eventi)", df.sort_values("goal_prob", ascending=False).head(5), lambda r: ("Marcatore", r['goal_prob'], r['goal_pick'])),
        ("5️⃣ Fisse 1 / 2 Alta Probabilità (6 Eventi)", df.assign(m=df[["p1","p2"]].max(axis=1)).sort_values("m", ascending=False).head(6), lambda r: ("1" if r['p1']>r['p2'] else "2", max(r['p1'],r['p2']), f"Esito {'1' if r['p1']>r['p2'] else '2'} • {max(r['p1'],r['p2']):.1f}%")),
        ("6️⃣ Over 0.5 Primo Tempo (6 Eventi)", df.sort_values("O05_1T", ascending=False).head(6), lambda r: ("Over 0.5 1T", r['O05_1T'], f"Over 0.5 1°T • {r['O05_1T']:.1f}%")),
        ("7️⃣ Spettacolo Over 2.5 (6 Eventi)", df.sort_values("Over2.5", ascending=False).head(6), lambda r: ("Over 2.5", r['Over2.5'], f"Over 2.5 • {r['Over2.5']:.1f}%")),
        ("8️⃣ Gol / Gol BTTS (6 Eventi)", df.sort_values("Gol", ascending=False).head(6), lambda r: ("GOL", r['Gol'], f"GOL • {r['Gol']:.1f}%")),
        ("9️⃣ Speciale Calci d'Angolo OVER (6 Eventi)", df.sort_values("ov95c", ascending=False).head(6), lambda r: ("Over Corner", r['cprob'], r['cpick'])),
        ("🔟 Speciale Calci d'Angolo UNDER 9.5 (5 Eventi)", df.sort_values("un95c", ascending=False).head(5), lambda r: ("Under 9.5 Corner", r['un95c'], f"Under 9.5 Corner • {r['un95c']:.0f}%")),
        ("1️⃣1️⃣ Goleada Over 3.5 (5 Eventi)", df.sort_values("Over3.5", ascending=False).head(5), lambda r: ("Over 3.5", r['Over3.5'], f"Over 3.5 • {r['Over3.5']:.1f}%")),
        ("1️⃣2️⃣ Multi-Risultati Esatti Standard (4 Eventi)", df.sort_values("1X", ascending=False).head(4), lambda r: ("Multi-Ris", 48.0, f"Esatti: {r['ris'][0][0]} / {r['ris'][1][0]} / {r['ris'][2][0]}")),
        ("1️⃣3️⃣ Multi-Risultati Alti 3-1, 4-1, 4-2 (4 Eventi)", df.sort_values("Over3.5", ascending=False).head(4), lambda r: ("Multi-Alti", 36.0, f"Alti: {r['ris_alti'][0][0]} / {r['ris_alti'][1][0]} / {r['ris_alti'][2][0]}")),
        ("1️⃣4️⃣ Parziale / Finale 1-1 Dominio (4 Eventi)", df.sort_values("PF11", ascending=False).head(4), lambda r: ("1/1", r['PF11'], f"Parz/Fin 1/1 • {r['PF11']:.1f}%")),
        ("1️⃣5️⃣ Maratona Combo 1X + Over 1.5 (6 Eventi)", df.sort_values("C1XO15", ascending=False).head(6), lambda r: ("1X+O1.5", r['C1XO15'], f"1X + O1.5 • {r['C1XO15']:.1f}%")),
        ("1️⃣6️⃣ Sistema Pareggi Puri X (5 Eventi)", df.sort_values("px", ascending=False).head(5), lambda r: ("X", r['px'], f"Esito X • {r['px']:.1f}%"))
    ]
    for idx, (tit, ds, fn) in enumerate(schedine):
        with st.expander(tit, expanded=(idx < 2)):
            q_tot, testo_wa = 1.0, [f"⚽ *{tit}*"]
            for _, r in ds.iterrows():
                mk_n, pr_v, lbl = fn(r)
                q_tot *= (100.0 / max(pr_v, 10.0))
                testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {lbl}")
                render_card(r, lbl)
            st.success(f"💰 Quota Stimata: **{q_tot:.2f}** | Puntata: **{puntata:.0f}€** ➡️ Vincita Potenziale: **{round(puntata*q_tot,2):.2f}€**")
            st.code("\n".join(testo_wa), language="text")

elif st.session_state.menu == "palinsesto":
    st.subheader("📅 Tutti i Match in Programma (Ordinati per Data/Ora)")
    df_ord = df.sort_values("SortDt")
    st.dataframe(df_ord[["DataOra", "Turno", "Lega", "Match", "1X", "px", "Over2.5", "cpick", "kpick", "sot_pick", "goal_pick"]].rename(columns={"DataOra":"Giorno/Ora","px":"X %","cpick":"Giocata Angoli","kpick":"Cartellini","sot_pick":"Top Tiratore","goal_pick":"Top Marcatore"}), use_container_width=True)

elif st.session_state.menu == "analisi":
    lg_s = st.selectbox("Seleziona Campionato:", scelte)
    sq_m = {x[0]: x for x in LEGHE[lg_s]}
    c1, c2 = st.columns(2)
    ca = c1.selectbox("Squadra Casa:", list(sq_m.keys()), 0)
    os = c2.selectbox("Squadra Ospite:", list(sq_m.keys()), 1)
    if ca != os:
        r = sim(sq_m[ca], sq_m[os])
        r["Lega"], r["Turno"], r["DataOra"], r["Match"] = lg_s, "Analisi Singola", "Simulazione 10.000 Partite", f"{ca} vs {os}"
        render_card(r, f"Consigliato: {'1X' if r['1X']>=r['X2'] else 'X2'} ({max(r['1X'],r['X2']):.1f}%)")
        st.subheader("🎯 Tabella Probabilità Giocatori (Tiri in Porta & Gol)")
        st.dataframe(pd.DataFrame(r["players_tbl"], columns=["Giocatore", "Squadra", "Over 0.5 Tiri Porta %", "Segna Gol %"]), use_container_width=True)
        chart_df = pd.DataFrame({"Probabilità %": [r['1X'], r['px'], r['O05_1T'], r['Over1.5'], r['Over2.5'], r['Over3.5'], r['Gol'], r['ov95c']]}, index=["1X", "Pareggio X", "Over 0.5 1°T", "Over 1.5", "Over 2.5", "Over 3.5", "GOL", "Over 9.5 Angoli"])
        st.bar_chart(chart_df, color="#10b981")
        st.success("**Top 6 Risultati Esatti:** " + "  •  ".join([f"**{x[0]}** ({x[1]:.1f}%)" for x in r['ris']]))
        st.info("**Top 3 Risultati Goleada (3+ Gol):** " + "  •  ".join([f"**{x[0]}** ({x[1]:.1f}%)" for x in r['ris_alti']]))

elif st.session_state.menu == "custom":
    mk = st.selectbox("Scegli Mercato:", ["1X", "X2", "px", "sot_prob", "goal_prob", "O05_1T", "Over1.5", "Over2.5", "Over3.5", "Gol", "ov95c", "un95c", "MG24", "C1XO15"])
    n_ev = st.slider("Numero Eventi (Multi-Giornata):", 2, 15, 8)
    q_tot, testo_wa = 1.0, [f"🎯 *Schedina Custom ({mk})*"]
    for _, r in df.sort_values(mk, ascending=False).head(n_ev).iterrows():
        q_tot *= (100.0 / max(r[mk], 10.0))
        lbl_c = r['sot_pick'] if mk == "sot_prob" else (r['goal_pick'] if mk == "goal_prob" else f"{mk} • {r[mk]:.1f}%")
        testo_wa.append(f"• {r['DataOra']} | {r['Match']} -> {lbl_c}")
        render_card(r, lbl_c)
    st.success(f"💰 Quota Combinata: **{q_tot:.2f}** | Puntata: **{puntata:.0f}€** ➡️ Vincita Potenziale: **{round(puntata*q_tot,2):.2f}€**")
    st.code("\n".join(testo_wa), language="text")
