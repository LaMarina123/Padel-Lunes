import os
import random
from datetime import datetime, timedelta
import streamlit as st
from fpdf import FPDF

st.set_page_config(page_title="Padel Addict", page_icon="🎾", layout="wide")

# --- CODE ADMINISTRATEUR ---
ADMIN_CODE = "admin"

st.markdown("""
    <style>
    .round-header { background-color: #2C3E50; color: white; padding: 10px; border-radius: 8px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; }
    .court-card { background-color: #E8F4F8; border-left: 5px solid #007FFF; padding: 15px; border-radius: 8px; margin-bottom: 10px; }
    .bench-card { background-color: #FEF9E7; border-left: 5px solid #F1C40F; padding: 15px; border-radius: 8px; margin-top: 10px; color: #7D6608; }
    </style>
""", unsafe_allow_html=True)

# --- DICTIONNAIRE DE TRADUCTION ---
LANGUAGES = {
    "Français": {
        "subtitle": "Gestionnaire & Générateur de Matchs (Montante-Descendante Individuelle)",
        "config_title": "### ⚙️ Paramètres de Session",
        "lang_select": "Choisir la langue :",
        "session_date": "Date de la session :",
        "start_time": "Heure de début :",
        "courts_available": "Nombre de terrains disponibles (1 = Supérieur) :",
        "rental_time": "Temps de location total :",
        "match_duration": "Durée d'une partie :",
        "player_management": "🔒 Gestion de la Liste Padel Addict ({})",
        "player_management_unlocked": "🔓 Gestion de la Liste Padel Addict ({})",
        "admin_prompt": "Entrez le code administrateur pour modifier la liste :",
        "admin_placeholder": "Code admin...",
        "admin_unlock_btn": "🔑 Déverrouiller",
        "admin_lock_btn": "🔒 Verrouiller la rubrique",
        "admin_error": "❌ Code administrateur incorrect.",
        "add_placeholder": "Nom du joueur...",
        "add_btn": "➕ Ajouter",
        "del_placeholder": "-- Sélectionner un joueur à retirer --",
        "del_btn": "🗑️ Supprimer",
        "select_today": "🎯 Sélectionnez les joueurs présents aujourd'hui ({}) :",
        "select_placeholder": "Choisissez les joueurs...",
        "exclude_expander": "🚫 Exclure un ou plusieurs joueurs d'un tour précis (Optionnel)",
        "exclude_round_label": "Tour {} ({}) - Joueurs au repos forcé :",
        "exclude_placeholder": "Aucun joueur exclu",
        "error_min_players": "❌ Il vous faut au moins {} joueurs sélectionnés pour remplir {} terrain(s) (Actuellement : {}).",
        "error_too_many_excluded": "❌ Tour {} : Trop de joueurs exclus ({}). Il ne reste que {} joueurs actifs pour {} places nécessaires.",
        "pdf_title": "PADEL ADDICT - {}",
        "pdf_time": "Heure",
        "pdf_court": "Terrain {}",
        "pdf_bench": "Joueurs au repos",
        "pdf_tour": "TOUR",
        "btn_generate": "🎲 Tirage au sort (Tour 1)",
        "btn_next_round": "➡️ Générer le Tour {} (Montante / Descendante)",
        "btn_reset": "🔄 Réinitialiser les Tirages",
        "btn_download": "📥 Télécharger le Planning (PDF)",
        "pdf_filename": "Planning_Padel_Addict.pdf",
        "schedule_title": "### 🗓️ Programme des Matchs",
        "court_label": "🎾 Terrain",
        "court_top": "🏆 Terrain 1 (Supérieur)",
        "court_bottom": "⬇️ Terrain {} (Inférieur)",
        "team1_label": "Équipe 1 :",
        "team2_label": "Équipe 2 :",
        "result_label": "Résultat du match :",
        "pending_option": "⏳ En attente du résultat...",
        "win_t1": "🏆 Équipe 1 Gagné (Équipe 2 Perdu)",
        "win_t2": "🏆 Équipe 2 Gagné (Équipe 1 Perdu)",
        "error_missing_results": "⚠️ Veuillez saisir le résultat (Gagné / Perdu) de tous les terrains du Tour {} avant de générer le tour suivant.",
        "max_rounds_reached": "✅ Tous les tours prévus ({} tours) pour cette session ont été générés !",
        "bench_label": "⏳ <b>Sur le banc pour ce tour :</b> ",
        "stats_expander": "📊 Vérifier l'équilibre des temps de repos par joueur",
        "pause_unit": "pause(s)",
        "logo_info": "💡 Placez 'logo.png' dans Téléchargements."
    },
    "English": {
        "subtitle": "Smart Match Manager (Individual King of the Court)",
        "config_title": "### ⚙️ Session Settings",
        "lang_select": "Choose language:",
        "session_date": "Session date:",
        "start_time": "Start time:",
        "courts_available": "Number of available courts (1 = Top):",
        "rental_time": "Total rental time:",
        "match_duration": "Match duration:",
        "player_management": "🔒 Padel Addict Player List Management ({})",
        "player_management_unlocked": "🔓 Padel Addict Player List Management ({})",
        "admin_prompt": "Enter admin code to edit the list:",
        "admin_placeholder": "Admin code...",
        "admin_unlock_btn": "🔑 Unlock",
        "admin_lock_btn": "🔒 Lock section",
        "admin_error": "❌ Incorrect admin code.",
        "add_placeholder": "Player name...",
        "add_btn": "➕ Add",
        "del_placeholder": "-- Select a player to remove --",
        "del_btn": "🗑️ Delete",
        "select_today": "🎯 Select players present today ({}):",
        "select_placeholder": "Choose players...",
        "exclude_expander": "🚫 Exclude one or more players from a specific round (Optional)",
        "exclude_round_label": "Round {} ({}) - Forced bench players:",
        "exclude_placeholder": "No excluded player",
        "error_min_players": "❌ You need at least {} selected players to fill {} court(s) (Currently: {}).",
        "error_too_many_excluded": "❌ Round {}: Too many excluded players ({}). Only {} active players left for {} spots needed.",
        "pdf_title": "PADEL ADDICT - {}",
        "pdf_time": "Time",
        "pdf_court": "Court {}",
        "pdf_bench": "Resting players",
        "pdf_tour": "ROUND",
        "btn_generate": "🎲 Random Draw (Round 1)",
        "btn_next_round": "➡️ Generate Round {} (Up / Down)",
        "btn_reset": "🔄 Reset Draws",
        "btn_download": "📥 Download Schedule (PDF)",
        "pdf_filename": "Padel_Addict_Schedule.pdf",
        "schedule_title": "### 🗓️ Match Schedule",
        "court_label": "🎾 Court",
        "court_top": "🏆 Court 1 (Top)",
        "court_bottom": "⬇️ Court {} (Bottom)",
        "team1_label": "Team 1:",
        "team2_label": "Team 2:",
        "result_label": "Match result:",
        "pending_option": "⏳ Pending result...",
        "win_t1": "🏆 Team 1 Won (Team 2 Lost)",
        "win_t2": "🏆 Team 2 Won (Team 1 Lost)",
        "error_missing_results": "⚠️ Please enter the result (Won / Lost) for all courts in Round {} before generating the next round.",
        "max_rounds_reached": "✅ All scheduled rounds ({} rounds) for this session have been generated!",
        "bench_label": "⏳ <b>On the bench for this round:</b> ",
        "stats_expander": "📊 Check bench balance per player",
        "pause_unit": "rest(s)",
        "logo_info": "💡 Place 'logo.png' in Downloads."
    },
    "Español": {
        "subtitle": "Gestor de Partidos (Sube y Baja Individual)",
        "config_title": "### ⚙️ Configuración de la Sesión",
        "lang_select": "Elegir idioma:",
        "session_date": "Fecha de la sesión:",
        "start_time": "Hora de inicio:",
        "courts_available": "Número de pistas disponibles (1 = Superior):",
        "rental_time": "Tiempo total de alquiler:",
        "match_duration": "Duración de un partido:",
        "player_management": "🔒 Gestión de la Lista Padel Addict ({})",
        "player_management_unlocked": "🔓 Gestión de la Lista Padel Addict ({})",
        "admin_prompt": "Introduce el código de administrador para editar la lista:",
        "admin_placeholder": "Código admin...",
        "admin_unlock_btn": "🔑 Desbloquear",
        "admin_lock_btn": "🔒 Bloquear sección",
        "admin_error": "❌ Código de administrador incorrecto.",
        "add_placeholder": "Nombre del jugador...",
        "add_btn": "➕ Añadir",
        "del_placeholder": "-- Seleccionar un jugador para eliminar --",
        "del_btn": "🗑️ Eliminar",
        "select_today": "🎯 Selecciona los jugadores presentes hoy ({}):",
        "select_placeholder": "Elige los jugadores...",
        "exclude_expander": "🚫 Excluir a uno o más jugadores de una ronda específica (Opcional)",
        "exclude_round_label": "Ronda {} ({}) - Jugadores en descanso forzado:",
        "exclude_placeholder": "Ningún jugador excluido",
        "error_min_players": "❌ Necesitas al menos {} jugadores seleccionados para llenar {} pista(s) (Actualmente: {}).",
        "error_too_many_excluded": "❌ Ronda {}: Demasiados jugadores excluidos ({}). Solo quedan {} jugadores activos para {} plazas necesarias.",
        "pdf_title": "PADEL ADDICT - {}",
        "pdf_time": "Hora",
        "pdf_court": "Pista {}",
        "pdf_bench": "Jugadores en descanso",
        "pdf_tour": "RONDA",
        "btn_generate": "🎲 Sorteo Inicial (Ronda 1)",
        "btn_next_round": "➡️ Generar Ronda {} (Sube / Baja)",
        "btn_reset": "🔄 Reiniciar Sorteos",
        "btn_download": "📥 Descargar Horario (PDF)",
        "pdf_filename": "Horario_Padel_Addict.pdf",
        "schedule_title": "### 🗓️ Programa de Partidos",
        "court_label": "🎾 Pista",
        "court_top": "🏆 Pista 1 (Superior)",
        "court_bottom": "⬇️ Pista {} (Inferior)",
        "team1_label": "Equipo 1:",
        "team2_label": "Equipo 2:",
        "result_label": "Resultado del partido:",
        "pending_option": "⏳ Pendiente de resultado...",
        "win_t1": "🏆 Equipo 1 Ganó (Equipo 2 Perdió)",
        "win_t2": "🏆 Equipo 2 Ganó (Equipo 1 Perdió)",
        "error_missing_results": "⚠️ Por favor, introduce el resultado (Ganado / Perdido) en todas las pistas de la Ronda {} antes de generar la siguiente.",
        "max_rounds_reached": "✅ ¡Todas las rondas previstas ({} rondas) para esta sesión han sido generadas!",
        "bench_label": "⏳ <b>En el banquillo para esta ronda:</b> ",
        "stats_expander": "📊 Comprobar el equilibrio de descansos por jugador",
        "pause_unit": "descanso(s)",
        "logo_info": "💡 Coloca 'logo.png' en Descargas."
    }
}

# --- INITIALISATION DE LA LANGUE ET DU STATUT ADMIN ---
if "lang" not in st.session_state:
    st.session_state.lang = "Français"

if "admin_unlocked" not in st.session_state:
    st.session_state.admin_unlocked = False

col_logo, col_title = st.columns([1, 4])
with col_logo:
    logo_path = os.path.expanduser("~/Downloads/logo.png")
    if os.path.exists(logo_path):
        st.image(logo_path, width=120)
    elif os.path.exists("logo.png"):
        st.image("logo.png", width=120)
    else:
        st.info(LANGUAGES[st.session_state.lang]["logo_info"])

with col_title:
    st.title("Padel Addict")
    st.subheader(LANGUAGES[st.session_state.lang]["subtitle"])

# --- GESTION DU FICHIER DE SAUVEGARDE ---
DB_FILE = "players_list.txt"

def load_players():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            players = [line.strip() for line in f.readlines() if line.strip()]
            if players:
                return players

    default_players = [
        "Gerald", "Marie-Noelle", "Rachide", "Massimo", "Claude",
        "Geoff", "Joanna", "Bernard", "Chris", "Fausta",
        "Elaine", "Carol", "Dave", "Peter", "Nathalie",
        "Jane", "Peter Teylor", "Sam", "TriinP", "Mario",
        "René", "Brian", "Eline", "Bo", "Richard"
    ]
    save_players(default_players)
    return default_players

def save_players(players_list):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        for player in sorted(players_list):
            f.write(f"{player}\n")

if "players" not in st.session_state:
    st.session_state.players = load_players()

if "rounds_results" not in st.session_state:
    st.session_state.rounds_results = []

if "bench_stats" not in st.session_state:
    st.session_state.bench_stats = {}

col_config, col_players = st.columns(2)

with col_config:
    t = LANGUAGES[st.session_state.lang]
    st.markdown(t["config_title"])

    st.markdown(f"**{t['lang_select']}**")
    col_fr, col_en, col_es = st.columns(3)
    with col_fr:
        is_fr_active = st.session_state.lang == "Français"
        if st.button("🇫🇷 Français", use_container_width=True, type="primary" if is_fr_active else "secondary", key="btn_lang_fr"):
            st.session_state.lang = "Français"
            st.rerun()
    with col_en:
        is_en_active = st.session_state.lang == "English"
        if st.button("🇬🇧 English", use_container_width=True, type="primary" if is_en_active else "secondary", key="btn_lang_en"):
            st.session_state.lang = "English"
            st.rerun()
    with col_es:
        is_es_active = st.session_state.lang == "Español"
        if st.button("🇪🇸 Español", use_container_width=True, type="primary" if is_es_active else "secondary", key="btn_lang_es"):
            st.session_state.lang = "Español"
            st.rerun()

    t = LANGUAGES[st.session_state.lang]
    st.markdown("<br>", unsafe_allow_html=True)

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        session_date = st.date_input(t["session_date"], value=datetime.today(), format="DD/MM/YYYY", key="di_session_date")
    with col_d2:
        start_time = st.time_input(t["start_time"], value=datetime.strptime("09:00", "%H:%M").time(), step=600, key="ti_start_time")

    # NOMBRE DE TERRAINS DE 1 À 4
    court_count = st.selectbox(t["courts_available"], [1, 2, 3, 4], index=1, key="sb_court_count")
    total_time_str = st.selectbox(t["rental_time"], ["1h30 (90 min)", "2h00 (120 min)"], index=0, key="sb_total_time")
    total_time = 90 if "90" in total_time_str else 120
    match_time = st.selectbox(t["match_duration"], [20, 30], index=0, key="sb_match_time")

with col_players:
    t = LANGUAGES[st.session_state.lang]

    expander_label = (
        t["player_management_unlocked"].format(len(st.session_state.players))
        if st.session_state.admin_unlocked
        else t["player_management"].format(len(st.session_state.players))
    )

    with st.expander(expander_label, expanded=st.session_state.admin_unlocked):
        if not st.session_state.admin_unlocked:
            st.caption(t["admin_prompt"])
            col_pwd, col_unlock = st.columns([3, 1])
            with col_pwd:
                entered_code = st.text_input(
                    t["admin_prompt"],
                    type="password",
                    placeholder=t["admin_placeholder"],
                    label_visibility="collapsed",
                    key="admin_code_input"
                )
            with col_unlock:
                if st.button(t["admin_unlock_btn"], use_container_width=True, key="btn_admin_unlock"):
                    if entered_code == ADMIN_CODE:
                        st.session_state.admin_unlocked = True
                        st.rerun()
                    else:
                        st.error(t["admin_error"])
        else:
            col_add_input, col_add_btn = st.columns([3, 1])
            with col_add_input:
                new_player = st.text_input(t["add_placeholder"], key="add_player_input", label_visibility="collapsed", placeholder=t["add_placeholder"])
            with col_add_btn:
                if st.button(t["add_btn"], use_container_width=True, key="btn_add_player"):
                    cleaned_name = new_player.strip()
                    if cleaned_name and cleaned_name not in st.session_state.players:
                        st.session_state.players.append(cleaned_name)
                        save_players(st.session_state.players)
                        st.rerun()

            col_del_select, col_del_btn = st.columns([3, 1])
            with col_del_select:
                player_to_delete = st.selectbox(t["del_placeholder"], [t["del_placeholder"]] + sorted(st.session_state.players), label_visibility="collapsed", key="sb_del_player")
            with col_del_btn:
                if st.button(t["del_btn"], use_container_width=True, type="secondary", key="btn_del_player"):
                    if player_to_delete and player_to_delete != t["del_placeholder"]:
                        st.session_state.players.remove(player_to_delete)
                        save_players(st.session_state.players)
                        st.rerun()

            if st.button(t["admin_lock_btn"], use_container_width=True, key="btn_admin_lock"):
                st.session_state.admin_unlocked = False
                st.rerun()

    st.markdown("---")
    current_selected = st.session_state.get("ms_players_today", [])

    selected_players = st.multiselect(
        t["select_today"].format(len(current_selected)),
        options=sorted(st.session_state.players),
        default=current_selected,
        placeholder=t["select_placeholder"],
        key="ms_players_today"
    )

    # --- SECTION : EXCLUSIONS PAR TOUR ---
    excluded_by_round = {}
    if selected_players:
        total_rounds_preview = total_time // match_time
        preview_dt = datetime.combine(session_date, start_time)
        with st.expander(t["exclude_expander"], expanded=False):
            for r in range(1, total_rounds_preview + 1):
                r_time_str = preview_dt.strftime("%H:%M")
                preview_dt += timedelta(minutes=match_time)
                prev_excl = [p for p in st.session_state.get(f"excl_round_{r}", []) if p in selected_players]
                excluded_by_round[r] = st.multiselect(
                    t["exclude_round_label"].format(r, r_time_str),
                    options=sorted(selected_players),
                    default=prev_excl,
                    placeholder=t["exclude_placeholder"],
                    key=f"excl_round_{r}"
                )

def generate_round_1():
    """Tirage au sort aléatoire uniquement pour le Tour 1."""
    t = LANGUAGES[st.session_state.lang]
    players_needed = court_count * 4
    if len(selected_players) < players_needed:
        st.error(t["error_min_players"].format(players_needed, court_count, len(selected_players)))
        return

    forced_bench = set(excluded_by_round.get(1, []))
    active_candidates = [p for p in selected_players if p not in forced_bench]
    if len(active_candidates) < players_needed:
        st.error(t["error_too_many_excluded"].format(1, len(forced_bench), len(active_candidates), players_needed))
        return

    random.shuffle(active_candidates)
    playing_r1 = active_candidates[:players_needed]
    extra_bench = active_candidates[players_needed:]
    bench_r1 = sorted(list(forced_bench) + extra_bench)

    courts_r1 = []
    for c in range(court_count):
        idx = c * 4
        courts_r1.append({
            "court": c + 1,
            "t1": [playing_r1[idx], playing_r1[idx+1]],
            "t2": [playing_r1[idx+2], playing_r1[idx+3]],
            "winner": None
        })

    bench_stats = {p: 0 for p in selected_players}
    for p in bench_r1:
        bench_stats[p] += 1

    round_time_str = datetime.combine(session_date, start_time).strftime("%H:%M")

    st.session_state.rounds_results = [{
        "round_num": 1,
        "time_str": round_time_str,
        "duration_str": f"{match_time} min",
        "courts": courts_r1,
        "bench": bench_r1
    }]
    st.session_state.bench_stats = bench_stats

def split_players_into_opposing_teams(players_on_court, prev_teams, prev_court_by_player, current_court):
    """
    Pour 4 joueurs présents sur `current_court` :
    - Sépare obligatoirement les coéquipiers du tour précédent (aucune équipe du tour précédent n'est reformée).
    - Sépare obligatoirement deux joueurs qui viennent du même terrain précédent.
    """
    p0, p1, p2, p3 = players_on_court[0], players_on_court[1], players_on_court[2], players_on_court[3]

    # Les 3 façons possibles de former 2 équipes de 2 joueurs :
    # Option 0 : [p0, p1] vs [p2, p3]
    # Option 1 : [p0, p2] vs [p1, p3]
    # Option 2 : [p0, p3] vs [p1, p2]
    partitions = [
        ([p0, p1], [p2, p3]),
        ([p0, p2], [p1, p3]),
        ([p0, p3], [p1, p2])
    ]

    # Normaliser les noms (strip) pour éviter tout problème d'espace
    prev_team_sets = [frozenset(p.strip() for p in pair) for pair in prev_teams if len(pair) == 2]

    valid_partitions = []
    for t1, t2 in partitions:
        set_t1 = frozenset(p.strip() for p in t1)
        set_t2 = frozenset(p.strip() for p in t2)

        # Vérification stricte : est-ce que t1 ou t2 était déjà une équipe au tour précédent ?
        if set_t1 in prev_team_sets or set_t2 in prev_team_sets:
            continue

        # Vérification : est-ce que deux joueurs viennent du même terrain précédent ?
        c_t1_0 = prev_court_by_player.get(t1[0].strip())
        c_t1_1 = prev_court_by_player.get(t1[1].strip())
        c_t2_0 = prev_court_by_player.get(t2[0].strip())
        c_t2_1 = prev_court_by_player.get(t2[1].strip())

        same_origin_in_team = (
            (c_t1_0 is not None and c_t1_0 == c_t1_1) or
            (c_t2_0 is not None and c_t2_0 == c_t2_1)
        )
        valid_partitions.append((same_origin_in_team, t1, t2))

    # Trier pour privilégier en priorité absolue les partitions où les joueurs venant du même terrain sont séparés
    if valid_partitions:
        random.shuffle(valid_partitions)
        valid_partitions.sort(key=lambda item: 1 if item[0] else 0)
        return valid_partitions[0][1], valid_partitions[0][2]

    # Sécurité ultime : croiser [p0, p2] vs [p1, p3] (garantit la séparation si p0+p1 et p2+p3 étaient les paires d'origine)
    return [p0, p2], [p1, p3]

def generate_next_round():
    """
    Calcule le tour suivant selon la règle Montante / Descendante :
    - L'équipe gagnante monte au terrain supérieur (ou reste sur le Terrain 1).
    - L'équipe perdante descend au terrain inférieur (ou va sur le banc si terrain le plus bas).
    - Les joueurs d'une même équipe précédente sont systématiquement séparés pour jouer
      l'un contre l'autre au tour suivant.
    """
    t = LANGUAGES[st.session_state.lang]
    last_round = st.session_state.rounds_results[-1]
    next_r_num = last_round["round_num"] + 1
    num_courts = len(last_round["courts"])
    players_needed = num_courts * 4

    # Vérifier que tous les matchs du tour précédent ont un vainqueur sélectionné
    for c in last_round["courts"]:
        if c.get("winner") not in ["t1", "t2"]:
            st.error(t["error_missing_results"].format(last_round["round_num"]))
            return

    forced_bench = set(excluded_by_round.get(next_r_num, []))
    if len(selected_players) - len(forced_bench) < players_needed:
        st.error(t["error_too_many_excluded"].format(next_r_num, len(forced_bench), len(selected_players) - len(forced_bench), players_needed))
        return

    # Enregistrer toutes les équipes du tour précédent et leur terrain d'origine
    prev_teams = []
    prev_court_by_player = {}
    winners = {}
    losers = {}
    for c in last_round["courts"]:
        c_num = c["court"]
        prev_teams.append(list(c["t1"]))
        prev_teams.append(list(c["t2"]))
        for p in c["t1"] + c["t2"]:
            prev_court_by_player[p.strip()] = c_num
        if c["winner"] == "t1":
            winners[c_num] = list(c["t1"])
            losers[c_num] = list(c["t2"])
        else:
            winners[c_num] = list(c["t2"])
            losers[c_num] = list(c["t1"])

    # Placement des joueurs sur leur terrain du tour suivant :
    # Terrain 1 = Supérieur | Terrain N = Inférieur
    court_players = {c: [] for c in range(1, num_courts + 1)}

    for c_num in range(1, num_courts + 1):
        # Les gagnants montent vers le terrain supérieur (c_num - 1), ou restent sur le 1
        target_win = max(1, c_num - 1)
        court_players[target_win].extend(winners[c_num])

        # Les perdants descendent vers le terrain inférieur (c_num + 1)
        if c_num < num_courts:
            court_players[c_num + 1].extend(losers[c_num])

    # Gestion du terrain inférieur (num_courts) et des joueurs du banc
    bottom_losers = losers[num_courts]
    prev_bench = last_round["bench"]
    bench_stats = st.session_state.bench_stats.copy()

    # Si aucun banc n'existe (ex: 4, 8, 12 ou 16 joueurs et aucune exclusion)
    if len(selected_players) == players_needed and not forced_bench:
        court_players[num_courts].extend(bottom_losers)
        new_bench = []
    else:
        # Nettoyer d'abord les exclusions forcées éventuelles sur tous les terrains
        for c_num in range(1, num_courts + 1):
            court_players[c_num] = [p for p in court_players[c_num] if p not in forced_bench]

        # Candidats pour compléter le terrain inférieur (et tout terrain ayant perdu un joueur exclu)
        already_assigned = {p for plist in court_players.values() for p in plist}
        pool_candidates = [p for p in (prev_bench + bottom_losers + selected_players) if p not in forced_bench and p not in already_assigned]
        unique_candidates = list(dict.fromkeys(pool_candidates))

        # Priorité absolue :
        # 1. Joueurs qui étaient sur le banc au tour précédent (prev_bench)
        # 2. Joueurs ayant le plus de pauses cumulées
        # 3. Hasard pour départager
        random.shuffle(unique_candidates)
        unique_candidates.sort(key=lambda p: (0 if p in prev_bench else 1, -bench_stats.get(p, 0)))

        # Compléter les terrains qui ont moins de 4 joueurs
        for c_num in range(1, num_courts + 1):
            while len(court_players[c_num]) < 4 and unique_candidates:
                court_players[c_num].append(unique_candidates.pop(0))

        new_bench = sorted(list(forced_bench) + unique_candidates)

    for p in new_bench:
        bench_stats[p] = bench_stats.get(p, 0) + 1

    # Former les équipes de chaque terrain en garantissant que les joueurs
    # qui changent de terrain jouent L'UN CONTRE L'AUTRE
    new_courts = []
    for c_num in range(1, num_courts + 1):
        t1, t2 = split_players_into_opposing_teams(court_players[c_num], prev_teams, prev_court_by_player, c_num)
        new_courts.append({
            "court": c_num,
            "t1": t1,
            "t2": t2,
            "winner": None
        })

    start_dt = datetime.combine(session_date, start_time) + timedelta(minutes=match_time * (next_r_num - 1))
    round_time_str = start_dt.strftime("%H:%M")

    st.session_state.rounds_results.append({
        "round_num": next_r_num,
        "time_str": round_time_str,
        "duration_str": f"{match_time} min",
        "courts": new_courts,
        "bench": new_bench
    })
    st.session_state.bench_stats = bench_stats

def encode_latin1(text):
    return text.encode("latin-1", "replace").decode("latin-1")

def generate_pdf(rounds):
    t = LANGUAGES[st.session_state.lang]
    pdf_filename = t["pdf_filename"]

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    date_formatted = session_date.strftime("%d/%m/%Y")
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 12, encode_latin1(t["pdf_title"].format(date_formatted)), ln=True, align="C")
    pdf.ln(3)

    num_courts = len(rounds[0]["courts"]) if rounds else court_count
    usable_width = 277.0
    w_time = 28.0
    w_bench = 62.0
    w_court = (usable_width - w_time - w_bench) / num_courts

    header_h = 11.0
    pdf.set_fill_color(205, 208, 211)
    pdf.set_draw_color(130, 130, 130)
    pdf.set_line_width(0.3)
    pdf.set_font("Helvetica", "B", 10)

    pdf.cell(w_time, header_h, encode_latin1(t["pdf_time"]), border=1, align="C", fill=True)
    for c_idx in range(1, num_courts + 1):
        pdf.cell(w_court, header_h, encode_latin1(t["pdf_court"].format(c_idx)), border=1, align="C", fill=True)
    pdf.cell(w_bench, header_h, encode_latin1(t["pdf_bench"]), border=1, align="C", fill=True)
    pdf.ln()

    row_h = 21.0
    for idx, r in enumerate(rounds):
        if pdf.get_y() + row_h > 198:
            pdf.add_page()
            pdf.set_fill_color(205, 208, 211)
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(w_time, header_h, encode_latin1(t["pdf_time"]), border=1, align="C", fill=True)
            for c_idx in range(1, num_courts + 1):
                pdf.cell(w_court, header_h, encode_latin1(t["pdf_court"].format(c_idx)), border=1, align="C", fill=True)
            pdf.cell(w_bench, header_h, encode_latin1(t["pdf_bench"]), border=1, align="C", fill=True)
            pdf.ln()

        is_shaded = (idx % 2 == 1)
        pdf.set_fill_color(242, 243, 245) if is_shaded else pdf.set_fill_color(255, 255, 255)

        x_start = pdf.get_x()
        y_start = pdf.get_y()

        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(w_time, row_h, encode_latin1(r.get("time_str", "")), border=1, align="C", fill=True)

        for c in r["courts"]:
            x_cell = pdf.get_x()
            pdf.rect(x_cell, y_start, w_court, row_h, style="DF")

            w_mark_1 = " (G)" if c.get("winner") == "t1" else (" (P)" if c.get("winner") == "t2" else "")
            w_mark_2 = " (G)" if c.get("winner") == "t2" else (" (P)" if c.get("winner") == "t1" else "")

            t1_str = f"{c['t1'][0]} + {c['t1'][1]}{w_mark_1}"
            t2_str = f"{c['t2'][0]} + {c['t2'][1]}{w_mark_2}"

            pdf.set_xy(x_cell, y_start + 3.0)
            pdf.set_font("Helvetica", "B" if c.get("winner") == "t1" else "", 9.5)
            pdf.cell(w_court, 5.0, encode_latin1(t1_str), align="C")

            pdf.set_xy(x_cell, y_start + 8.0)
            pdf.set_font("Helvetica", "B", 9.0)
            pdf.cell(w_court, 5.0, "VS", align="C")

            pdf.set_xy(x_cell, y_start + 13.0)
            pdf.set_font("Helvetica", "B" if c.get("winner") == "t2" else "", 9.5)
            pdf.cell(w_court, 5.0, encode_latin1(t2_str), align="C")

            pdf.set_xy(x_cell + w_court, y_start)

        x_bench = pdf.get_x()
        pdf.rect(x_bench, y_start, w_bench, row_h, style="DF")
        bench_text = ", ".join(r["bench"]) if r["bench"] else "-"
        pdf.set_font("Helvetica", "", 9.5)

        lines_est = pdf.multi_cell(w_bench - 4, 5.0, encode_latin1(bench_text), split_only=True)
        total_txt_h = len(lines_est) * 5.0
        y_offset = max(2.0, (row_h - total_txt_h) / 2.0)
        pdf.set_xy(x_bench + 2, y_start + y_offset)
        pdf.multi_cell(w_bench - 4, 5.0, encode_latin1(bench_text), align="C")

        pdf.set_xy(x_start, y_start + row_h)

    pdf.output(pdf_filename)
    return pdf_filename

st.markdown("---")
t = LANGUAGES[st.session_state.lang]
col_b1, col_b2, col_b3 = st.columns(3)

with col_b1:
    if st.button(t["btn_generate"], use_container_width=True, type="primary", key="btn_generate_matches"):
        generate_round_1()

with col_b2:
    if st.button(t["btn_reset"], use_container_width=True, key="btn_reset_draws"):
        st.session_state.rounds_results = []
        st.session_state.bench_stats = {}
        st.rerun()

if st.session_state.rounds_results:
    with col_b3:
        pdf_file = generate_pdf(st.session_state.rounds_results)
        with open(pdf_file, "rb") as f:
            st.download_button(
                label=t["btn_download"],
                data=f,
                file_name=t["pdf_filename"],
                mime="application/pdf",
                use_container_width=True
            )

    if st.session_state.bench_stats:
        with st.expander(t["stats_expander"], expanded=False):
            stats_sorted = sorted(st.session_state.bench_stats.items(), key=lambda x: (-x[1], x[0]))
            cols_stats = st.columns(4)
            for idx, (player_name, count) in enumerate(stats_sorted):
                with cols_stats[idx % 4]:
                    st.write(f"**{player_name}** : {count} {t['pause_unit']}")

    st.markdown(t["schedule_title"])
    max_rounds = total_time // match_time

    for r_idx, r in enumerate(st.session_state.rounds_results):
        st.markdown(f"<div class='round-header'>🔄 {t['pdf_tour']} {r['round_num']} - {r.get('time_str', '')} ({r['duration_str']})</div>", unsafe_allow_html=True)

        num_r_courts = len(r['courts'])
        court_cols = st.columns(num_r_courts)
        for i, c in enumerate(r['courts']):
            with court_cols[i]:
                if c['court'] == 1:
                    c_title = t['court_top']
                elif c['court'] == num_r_courts:
                    c_title = t['court_bottom'].format(c['court'])
                else:
                    c_title = f"{t['court_label']} {c['court']}"

                t1_badge = "✅ " if c.get("winner") == "t1" else ("❌ " if c.get("winner") == "t2" else "")
                t2_badge = "✅ " if c.get("winner") == "t2" else ("❌ " if c.get("winner") == "t1" else "")

                st.markdown(f"""
                <div class='court-card'>
                    <b>{c_title}</b><br><br>
                    👥 <b>{t['team1_label']}</b> {t1_badge}{c['t1'][0]} + {c['t1'][1]}<br>
                    <span style='color:red; font-weight:bold;'>VS</span><br>
                    👥 <b>{t['team2_label']}</b> {t2_badge}{c['t2'][0]} + {c['t2'][1]}
                </div>
                """, unsafe_allow_html=True)

                # Sélecteur de résultat (Gagné / Perdu)
                options_res = [t["pending_option"], t["win_t1"], t["win_t2"]]
                current_idx = 0
                if c.get("winner") == "t1":
                    current_idx = 1
                elif c.get("winner") == "t2":
                    current_idx = 2

                # Désactiver la modification des anciens tours si un tour suivant est déjà généré
                is_locked = (r_idx < len(st.session_state.rounds_results) - 1)
                choice = st.selectbox(
                    t["result_label"],
                    options_res,
                    index=current_idx,
                    key=f"res_r{r['round_num']}_c{c['court']}",
                    disabled=is_locked
                )

                new_winner = "t1" if choice == t["win_t1"] else ("t2" if choice == t["win_t2"] else None)
                if new_winner != c.get("winner"):
                    st.session_state.rounds_results[r_idx]["courts"][i]["winner"] = new_winner
                    st.rerun()

        if r['bench']:
            st.markdown(f"<div class='bench-card'>{t['bench_label']}{', '.join(r['bench'])}</div>", unsafe_allow_html=True)

    # Bouton pour générer le tour suivant en fonction des résultats
    current_round_count = len(st.session_state.rounds_results)
    if current_round_count < max_rounds:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(t["btn_next_round"].format(current_round_count + 1), use_container_width=True, type="primary", key="btn_generate_next"):
            generate_next_round()
            st.rerun()
    else:
        st.success(t["max_rounds_reached"].format(max_rounds))

