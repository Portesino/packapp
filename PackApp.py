import streamlit as st
import json
import os

st.set_page_config(page_title="Zeltcamping Checkliste", layout="wide")

SAVE_FILE = "checklist.json"

# ---------- iPhone UI Optimierung ----------
st.markdown("""
<style>

/* iPhone: größere Checkboxen */
input[type=checkbox] {
    transform: scale(1.6);
    margin-right: 14px;
}

/* iPhone: größere Schrift */
html, body, [class*="css"] {
    font-size: 18px;
    line-height: 1.55;
}

/* iPhone: mehr Abstand zwischen Items */
.row-widget.stCheckbox {
    padding-top: 10px;
    padding-bottom: 10px;
}

/* Sticky Header für Zusammenfassung */
.summary-box {
    position: sticky;
    top: 0;
    background-color: #ffffffee;
    padding: 12px;
    border-bottom: 1px solid #ddd;
    z-index: 999;
}

/* Mobile Layout: Spalten untereinander */
@media (max-width: 600px) {
    .css-1kyxreq, .css-1r6slb0, .css-12w0qpk {
        flex-direction: column !important;
    }
}

</style>
""", unsafe_allow_html=True)

# ---------- Items ----------
ITEMS = [
    {"cat": "Schlafen", "name": "Kissen", "loc": "", "weight": 0},
    {"cat": "Schlafen", "name": "Fleecedecke", "loc": "", "weight": 0},
    {"cat": "Schlafen", "name": "Matratzen (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Schlafen", "name": "Topper", "loc": "", "weight": 0},
    {"cat": "Schlafen", "name": "Sleeping Bed", "loc": "", "weight": 0},
    {"cat": "Schlafen", "name": "Spannbetttuch", "loc": "", "weight": 0},
    {"cat": "Schlafen", "name": "Schlafsäcke", "loc": "", "weight": 0},

    {"cat": "Zelt & Aufbau", "name": "Pavillon Vorzelt (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Zelt & Aufbau", "name": "Pavillon Sommer", "loc": "", "weight": 0},
    {"cat": "Zelt & Aufbau", "name": "Zelt Paul", "loc": "", "weight": 0},
    {"cat": "Zelt & Aufbau", "name": "Zeltteppich (DK)", "loc": "DK", "weight": 0},
    {"cat": "Zelt & Aufbau", "name": "Hammer + Heringe (DK)", "loc": "DK", "weight": 0},
    {"cat": "Zelt & Aufbau", "name": "Sonnensegel", "loc": "", "weight": 0},
    {"cat": "Zelt & Aufbau", "name": "Lichterkette (ZA)", "loc": "ZA", "weight": 0},

    {"cat": "Ordnung & Haushalt", "name": "Besen (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Ordnung & Haushalt", "name": "Fußmatte", "loc": "", "weight": 0},
    {"cat": "Ordnung & Haushalt", "name": "Mülltüten (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Ordnung & Haushalt", "name": "Müllsackständer (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Ordnung & Haushalt", "name": "Wäschespinne (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Ordnung & Haushalt", "name": "Handstaubsauger", "loc": "", "weight": 0},

    {"cat": "Organizer & Schränke", "name": "Zeltschrankwürfel (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Organizer & Schränke", "name": "Zelthängeschrank (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Organizer & Schränke", "name": "Organizerhängeschrank flach (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Organizer & Schränke", "name": "Organizerhängeschrank groß (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Organizer & Schränke", "name": "Schrank", "loc": "", "weight": 0},
    {"cat": "Organizer & Schränke", "name": "Küchenschrank (DK)", "loc": "DK", "weight": 9.5},
    {"cat": "Organizer & Schränke", "name": "Spülkiste", "loc": "", "weight": 0},
    {"cat": "Organizer & Schränke", "name": "Essenskiste", "loc": "", "weight": 0},
    {"cat": "Organizer & Schränke", "name": "Spielzeugkiste", "loc": "", "weight": 0},

    {"cat": "Küche & Kochen", "name": "Kocher induktiv (DK)", "loc": "DK", "weight": 5},
    {"cat": "Küche & Kochen", "name": "Gasgrill", "loc": "", "weight": 0},
    {"cat": "Küche & Kochen", "name": "Gas (DK)", "loc": "DK", "weight": 0},
    {"cat": "Küche & Kochen", "name": "Geschirr", "loc": "", "weight": 0},
    {"cat": "Küche & Kochen", "name": "Töpfe / Pfannen Set", "loc": "", "weight": 0},
    {"cat": "Küche & Kochen", "name": "Senseo (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Küche & Kochen", "name": "Tassen", "loc": "", "weight": 0},
    {"cat": "Küche & Kochen", "name": "Thermoskanne", "loc": "", "weight": 0},

    {"cat": "Kühlung", "name": "Kühltasche klein (Bollerwagen)", "loc": "Bollerwagen", "weight": 0},
    {"cat": "Kühlung", "name": "Kühlbox (Auto)", "loc": "Auto", "weight": 0},

    {"cat": "Wasser", "name": "Wasserkanister (DK)", "loc": "DK", "weight": 0},
    {"cat": "Wasser", "name": "Wasserschlauch / Anschluss (ZA)", "loc": "ZA", "weight": 0},

    {"cat": "Strom & Technik", "name": "Stromkabel + Adapter 2× (DK)", "loc": "DK", "weight": 0},
    {"cat": "Strom & Technik", "name": "Kabeltrommel (DK)", "loc": "DK", "weight": 0},
    {"cat": "Strom & Technik", "name": "Mehrfachsteckdose", "loc": "", "weight": 0},
    {"cat": "Strom & Technik", "name": "Verlängerungskabel extra", "loc": "", "weight": 0},
    {"cat": "Strom & Technik", "name": "Powerbank", "loc": "", "weight": 0},
    {"cat": "Strom & Technik", "name": "Bluetooth Box + Kabel (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Strom & Technik", "name": "Insektenfalle (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Strom & Technik", "name": "Lampen (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Strom & Technik", "name": "Batterien", "loc": "", "weight": 0},
    {"cat": "Strom & Technik", "name": "iPad + Halter (Bus)", "loc": "Bus", "weight": 0},

    {"cat": "Möbel", "name": "Tisch", "loc": "", "weight": 0},
    {"cat": "Möbel", "name": "Stühle 4× (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Möbel", "name": "2 Hocker", "loc": "", "weight": 0},
    {"cat": "Möbel", "name": "Kissen für Stuhl", "loc": "", "weight": 0},

    {"cat": "Mobilität", "name": "Helme (DB)", "loc": "DB", "weight": 0},
    {"cat": "Mobilität", "name": "Roller (DB)", "loc": "DB", "weight": 0},
    {"cat": "Mobilität", "name": "Schlösser 2×", "loc": "", "weight": 0},

    {"cat": "Werkzeug & Zubehör", "name": "Luftpumpe elektrisch (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Werkzeug & Zubehör", "name": "Luftpumpe Akku 2×", "loc": "", "weight": 0},
    {"cat": "Werkzeug & Zubehör", "name": "Luftpumpe manuell", "loc": "", "weight": 0},
    {"cat": "Werkzeug & Zubehör", "name": "Seil (DK)", "loc": "DK", "weight": 0},
    {"cat": "Werkzeug & Zubehör", "name": "Expander (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Werkzeug & Zubehör", "name": "Magnete (ZA)", "loc": "ZA", "weight": 0},
    {"cat": "Werkzeug & Zubehör", "name": "Keile", "loc": "", "weight": 0},

    {"cat": "Kleidung & Hygiene", "name": "Hygieneartikel", "loc": "", "weight": 0},
    {"cat": "Kleidung & Hygiene", "name": "Picknickdecke", "loc": "", "weight": 0},
    {"cat": "Kleidung & Hygiene", "name": "Trollen Kleider 2×", "loc": "", "weight": 0},
    {"cat": "Kleidung & Hygiene", "name": "Marlene Tasche (DB)", "loc": "DB", "weight": 0},

    {"cat": "Insekten & Outdoor", "name": "Mückenklatsche", "loc": "", "weight": 0},

    {"cat": "Transport", "name": "Dachbox inkl. Schlüssel", "loc": "DB", "weight": 0},
    {"cat": "Transport", "name": "Zeltanhänger (ZA)", "loc": "ZA", "weight": 0},
]

# ---------- Persistenz ----------
def load_state():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    return {item["name"]: False for item in ITEMS}

def save_state(state):
    with open(SAVE_FILE, "w") as f:
        json.dump(state, f)

if "checked" not in st.session_state:
    st.session_state.checked = load_state()

# ---------- UI ----------
st.title("🏕️ Zeltcamping – iPhone Edition")

# Sticky Summary
packed_items = sum(1 for v in st.session_state.checked.values() if v)
total_items = len(ITEMS)

st.markdown(f"""
<div class="summary-box">
<b>📊 Zusammenfassung:</b> {packed_items}/{total_items} gepackt
</div>
""", unsafe_allow_html=True)

# Filter
st.sidebar.header("Filter")
locations = sorted(set([item["loc"] for item in ITEMS if item["loc"]]))
loc_filter = st.sidebar.selectbox("Verstaumedium", ["(alle)"] + locations)

# Reset
if st.sidebar.button("Alles zurücksetzen"):
    st.session_state.checked = {item["name"]: False for item in ITEMS}
    save_state(st.session_state.checked)
    st.rerun()

# ---------- Anzeige ----------
cats = sorted(set(item["cat"] for item in ITEMS))

for cat in cats:
    with st.expander(cat, expanded=False):
        for item in [i for i in ITEMS if i["cat"] == cat]:

            if loc_filter != "(alle)" and item["loc"] != loc_filter:
                continue

            checked = st.checkbox(
                f"{item['name']}  |  📦 {item['loc'] if item['loc'] else '-'}",
                value=st.session_state.checked[item["name"]],
                key=f"chk_{item['name']}"
            )

            st.session_state.checked[item["name"]] = checked
            save_state(st.session_state.checked)
