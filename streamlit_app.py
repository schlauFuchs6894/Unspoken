import streamlit as st
import random
import pandas as pd
import plotly.express as px   # <--- Stelle sicher, dass Plotly installiert ist!

st.set_page_config(
    page_title="Imposter ohne Wort",
    page_icon="🕵️‍♂️",
    layout="centered"
)

# --- SESSION STATE INITIALISIERUNG ---
if "phase" not in st.session_state:
    st.session_state.phase = "setup"
if "num_players" not in st.session_state:
    st.session_state.num_players = 0
if "player_names" not in st.session_state:
    st.session_state.player_names = []
if "current_player" not in st.session_state:
    st.session_state.current_player = 1
if "imposter" not in st.session_state:
    st.session_state.imposter = None
if "word" not in st.session_state:
    st.session_state.word = ""
if "votes" not in st.session_state:
    st.session_state.votes = {}
if "winner" not in st.session_state:
    st.session_state.winner = None

# --- WORTLISTE ---
word_list = [
    "Apfel", "Schule", "Auto", "Katze", "Pizza", "Fernsehen", "Zug",
    "Zahnarzt", "Tisch", "Computer", "Hund", "Meer", "Buch", "Ball", "Haus"
]

# --- HINWEISIDEEN ---
hints = [
    "Sag ein Adjektiv, das dazu passt!",
    "Sag etwas, das man damit macht!",
    "Sag einen Ort, an dem man das findet!",
    "Sag eine Farbe, die dazu passt!",
    "Sag etwas, das dazu ähnlich ist!",
    "Sag, wann man das benutzt!",
    "Sag ein Gefühl, das man dabei hat!"
]

# --- TÜRKIS-STYLING ---
TURQUOISE = "#40E0D0"

st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: #e6fffb;
        }}
        .stButton>button {{
            background-color: {TURQUOISE};
            color: white;
            font-weight: bold;
            border-radius: 10px;
            border: none;
        }}
        .stButton>button:hover {{
            background-color: #26b7aa;
            color: white;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# --- PHASE 1: ANZAHL SPIELER ---
if st.session_state.phase == "setup":
    st.title("🕵️‍♂️ Imposter ohne Wort")
    st.write("Gib zuerst die Anzahl der Spieler ein.")

    num = st.number_input("Anzahl der Spieler:", min_value=3, max_value=10, step=1)
    if st.button("Weiter"):
        st.session_state.num_players = num
        st.session_state.phase = "names"
        st.rerun()

# --- PHASE 2: NAMEN EINGEBEN ---
elif st.session_state.phase == "names":
    st.title("🙋‍♂️ Namen der Spieler")
    names = []
    for i in range(1, st.session_state.num_players + 1):
        name = st.text_input(f"Name von Spieler {i}:", key=f"name_{i}")
        names.append(name)

    if all(names) and st.button("Spiel starten"):
        st.session_state.player_names = names
        st.session_state.imposter = random.randint(1, st.session_state.num_players)
        st.session_state.word = random.choice(word_list)
        st.session_state.current_player = 1
        st.session_state.phase = "show_word"
        st.rerun()

# --- PHASE 3: SPIELER SIEHT WORT / IMPOSTER ---
elif st.session_state.phase == "show_word":
    player_name = st.session_state.player_names[st.session_state.current_player - 1]
    st.title("🔍 Spieler-Runde")
    st.write(f"👉 {player_name} ist dran.")

    if st.button(f"Ich bin {player_name}"):
        if st.session_state.current_player == st.session_state.imposter:
            st.session_state.reveal = "😈 Du bist der Imposter!"
            st.session_state.hint = random.choice(hints)
        else:
            st.session_state.reveal = f"📝 Dein Wort ist: **{st.session_state.word}**"
            st.session_state.hint = random.choice(hints)
        st.session_state.phase = "reveal"
        st.rerun()

# --- PHASE 4: ANZEIGE DES WORTS UND HINWEIS ---
elif st.session_state.phase == "reveal":
    st.subheader(st.session_state.reveal)
    st.info(f"💡 Hinweis-Idee: {st.session_state.hint}")

    if st.button("Weiter"):
        if st.session_state.current_player < st.session_state.num_players:
            st.session_state.current_player += 1
            st.session_state.phase = "show_word"
        else:
            st.session_state.phase = "voting"
            st.session_state.votes = {name: 0 for name in st.session_state.player_names}
        st.rerun()

# --- PHASE 5: ABSTIMMUNG ---
elif st.session_state.phase == "voting":
    st.title("🗳️ Abstimmung")
    st.write("Wählt gemeinsam, wer der Imposter ist.")

    selections = {}
    for name in st.session_state.player_names:
        selections[name] = st.checkbox(f"{name} wählen")

    if st.button("Abstimmung abschließen"):
        for name, checked in selections.items():
            if checked:
                st.session_state.votes[name] += 1
        st.session_state.phase = "result"
        st.rerun()

# --- PHASE 6: ERGEBNIS MIT BALKENDIAGRAMM ---
elif st.session_state.phase == "result":
    st.title("🏁 Ergebnis")

    votes_df = pd.DataFrame({
        "Spieler": list(st.session_state.votes.keys()),
        "Stimmen": list(st.session_state.votes.values())
    })

    fig = px.bar(
        votes_df,
        x="Spieler",
        y="Stimmen",
        text="Stimmen",
        title="Abstimmungsergebnisse",
        color_discrete_sequence=[TURQUOISE]
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        xaxis_title=None,
        yaxis_title="Stimmen",
        plot_bgcolor="#e6fffb",
        paper_bgcolor="#e6fffb",
        title_font=dict(color="#008b8b")
    )

    st.plotly_chart(fig, use_container_width=True)

    max_votes = max(st.session_state.votes.values())
    most_voted = [n for n, v in st.session_state.votes.items() if v == max_votes]
    imposter_name = st.session_state.player_names[st.session_state.imposter - 1]

    if imposter_name in most_voted:
        st.success("🎉 Die Gruppe gewinnt! Der Imposter wurde enttarnt!")
    else:
        st.error("😈 Der Imposter gewinnt! Niemand hat ihn erkannt!")

    st.write(f"Der Imposter war: **{imposter_name}**")
    st.write(f"Das geheime Wort war: **{st.session_state.word}**")

    if st.button("🔁 Noch ein Spiel"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
