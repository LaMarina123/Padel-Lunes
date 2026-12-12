import json
import os
import random
from datetime import date, datetime, time, timedelta
import streamlit as st
from fpdf import FPDF

st.set_page_config(page_title="Padel Lunes", page_icon="🎾", layout="wide")

# --- CODE ADMINISTRATEUR ---
ADMIN_CODE = "admin"

st.markdown("""
    <style>
    .round-header { background-color: #2C3E50; color: white; padding: 10px; border-radius: 8px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; }
    .court-card { background-color: #E8F4F8; border-left: 5px solid #007FFF; padding: 15px; border-radius: 8px; margin-bottom: 10px; }
    .bench-card { background-color: #FEF9E7; border-left: 5px solid #F1C40F; padding: 15px; border-radius: 8px; margin-top: 10px; color: #7D6608; }
    .history-box { background-color: #F8F9FA; border: 1px solid #D6DBDF; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
    .future-box { background-color: #EAFAF1; border-left: 5px solid #2ECC71; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
    </style>
""", unsafe_allow_html=True)

# --- DICTIONNAIRE DE TRADUCTION ---
LANGUAGES = {
    "Français": {
        "subtitle": "Gestionnaire & Générateur de Matchs (Montante-Descendante Individuelle)",
        "guide_expander": "📖 Mode d'emploi de l'application (Français / English / Español)",
        "guide_download_btn": "📥 Télécharger le Mode d'Emploi (PDF - Français)",
        "guide_pdf_filename": "Mode_Emploi_Padel_Lunes_FR.pdf",
        "guide_md": """
### 1. Démarrer une session (Configuration)
* **Langue et horaire :** Choisissez la langue (Français, English, Español), la date et l'heure de début.
* **Terrains et durée :** Sélectionnez le nombre de terrains (**1 à 4**), la durée totale de location (1h30 ou 2h00) et la durée d'un match (20 ou 30 min).
* **Joueurs présents :** Sélectionnez tous les participants du jour dans le menu déroulant à droite.
* *Optionnel — Exclusions :* Ouvrez la rubrique d'exclusion pour mettre un joueur au repos forcé sur un tour précis (arrivée tardive ou départ anticipé).

### 2. Déroulement des tours (Montante-Descendante)
1. **Tour 1 (Tirage) :** Cliquez sur **« 🎲 Tirage au sort (Tour 1) »** pour créer aléatoirement les équipes et le banc du premier match.
2. **Fin des matchs :** Sous chaque terrain, ouvrez le menu **« Résultat du match »** et choisissez l'équipe gagnante (*Équipe 1 Gagné* ou *Équipe 2 Gagné*).
3. **Tours suivants :** Cliquez sur **« ➡️ Générer le Tour suivant »** pour calculer automatiquement les nouveaux matchs.
4. **Fin de session :** Cliquez sur **« 📥 Télécharger le Planning (PDF) »** pour exporter ou imprimer la feuille complète des résultats.

### 3. Règles automatiques de rotation
* **Hiérarchie des terrains :** Le **Terrain 1** est le terrain supérieur (principal) ; le dernier terrain (2, 3 ou 4) est le terrain inférieur.
* **Montée et descente :** L'équipe gagnante monte vers le terrain supérieur (ou reste sur le Terrain 1). L'équipe perdante descend vers le terrain inférieur.
* **Séparation systématique des paires :** Dès que deux joueurs changent de terrain ensemble (ou restent sur le Terrain 1), ils sont séparés et jouent **l'un contre l'autre** au tour suivant.
* **Gestion équitable du banc :** S'il y a des remplaçants, les perdants du terrain inférieur passent sur le banc et les joueurs au repos entrent sur ce terrain en priorité.

### 4. Gestion de la liste permanente des joueurs
* **Sur l'application :** Cliquez sur **« 🔒 Gestion de la Liste Padel Lunes »**, entrez le code administrateur `admin`, puis ajoutez ou supprimez des joueurs.
* **Sauvegarde définitive sur GitHub :** Modifiez directement le fichier `players_padel_lunes.txt` (un prénom par ligne) dans votre dépôt GitHub `padel-lunes`.
""",
        "guide_pdf_sections": [
            ("1. Demarrer une session (Configuration)", [
                "- Langue et horaire : Choisissez la langue (Francais, English, Espanol), la date et l'heure de debut.",
                "- Terrains et duree : Selectionnez le nombre de terrains (1 a 4), la duree totale (1h30 ou 2h00) et la duree d'un match (20 ou 30 min).",
                "- Joueurs presents : Selectionnez les participants du jour dans le menu deroulant a droite.",
                "- Optionnel (Exclusions) : Mettez un joueur au repos force sur un tour precis (arrivee tardive ou depart anticipe)."
            ]),
            ("2. Deroulement des tours (Montante-Descendante)", [
                "1. Tour 1 (Tirage) : Cliquez sur 'Tirage au sort (Tour 1)' pour creer aleatoirement les equipes et le banc.",
                "2. Fin des matchs : Sous chaque terrain, choisissez l'equipe gagnante dans 'Resultat du match'.",
                "3. Tours suivants : Cliquez sur 'Generer le Tour suivant' pour calculer automatiquement les nouveaux matchs.",
                "4. Fin de session : Cliquez sur 'Telecharger le Planning (PDF)' pour exporter la feuille complete."
            ]),
            ("3. Regles automatiques de rotation", [
                "- Hierarchie : Le Terrain 1 est le terrain superieur ; le dernier terrain (2, 3 ou 4) est le terrain inferieur.",
                "- Montee et descente : L'equipe gagnante monte vers le Terrain 1 (ou y reste). L'equipe perdante descend.",
                "- Separation des paires : Quand deux joueurs changent de terrain ensemble, ils jouent l'un contre l'autre au tour suivant.",
                "- Gestion du banc : Les perdants du terrain inferieur vont sur le banc et les joueurs au repos entrent en priorite."
            ]),
            ("4. Gestion de la liste permanente des joueurs", [
                "- Sur l'application : Ouvrez 'Gestion de la Liste Padel Lunes', entrez le code admin, puis ajoutez/supprimez des joueurs.",
                "- Sur GitHub : Modifiez le fichier players_padel_lunes.txt (un prenom par ligne) pour une sauvegarde permanente."
            ])
        ],
        "config_title": "### ⚙️ Paramètres de Session",
        "lang_select": "Choisir la langue :",
        "session_date": "Date de la session :",
        "start_time": "Heure de début :",
        "courts_available": "Nombre de terrains disponibles (1 = Supérieur) :",
        "rental_time": "Temps de location total :",
        "match_duration": "Durée d'une partie :",
        "player_management": "🔒 Gestion de la Liste Padel Lunes ({})",
        "player_management_unlocked": "🔓 Gestion de la Liste Padel Lunes ({})",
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
        "pdf_title": "PADEL LUNES - {}",
        "pdf_time": "Heure",
        "pdf_court": "Terrain {}",
        "pdf_bench": "Joueurs au repos",
        "pdf_tour": "TOUR",
        "btn_generate": "🎲 Tirage au sort (Tour 1)",
        "btn_next_round": "➡️ Générer le Tour {} (Montante / Descendante)",
        "btn_reset": "🔄 Réinitialiser les Tirages",
        "btn_download": "📥 Télécharger le Planning (PDF)",
        "pdf_filename": "Planning_Padel_Lunes.pdf",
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
        "logo_info": "💡 Placez 'logo.png' dans Téléchargements.",
        "memory_expander": "🧠 Mémoire : 3 Dernières Dates, Toutes les Sessions & Future Date",
        "last_3_title": "🕒 Les 3 dernières dates",
        "future_date_title": "⏭️ Future date planifiée",
        "all_sessions_title": "📚 Toutes les sessions enregistrées ({})",
        "future_date_input": "Prochaine date prévue :",
        "future_time_input": "Heure prévue :",
        "future_players_input": "Joueurs prévus :",
        "save_future_btn": "📌 Enregistrer la future date",
        "load_future_btn": "🚀 Charger cette future date dans la session",
        "save_current_btn": "💾 Enregistrer la session actuelle",
        "load_session_btn": "📂 Charger",
        "delete_session_btn": "🗑️",
        "no_past_sessions": "Aucune session enregistrée pour le moment.",
        "no_future_session": "Aucune future date enregistrée pour le moment."
    },
    "English": {
        "subtitle": "Smart Match Manager (Individual King of the Court)",
        "guide_expander": "📖 User Guide (Français / English / Español)",
        "guide_download_btn": "📥 Download User Guide (PDF - English)",
        "guide_pdf_filename": "User_Guide_Padel_Lunes_EN.pdf",
        "guide_md": """
### 1. Start a Session (Settings)
* **Language & Time:** Choose the language (Français, English, Español), session date, and start time.
* **Courts & Duration:** Select the number of courts (**1 to 4**), total rental time (1h30 or 2h00), and match duration (20 or 30 min).
* **Present Players:** Select all players attending today from the dropdown list on the right.
* *Optional — Exclusions:* Expand the exclusion section to force a player to rest on a specific round (late arrival or early departure).

### 2. Running Rounds (King of the Court)
1. **Round 1 (Draw):** Click **« 🎲 Random Draw (Round 1) »** to randomly generate the initial teams and bench.
2. **End of Matches:** Under each court, open **« Match result »** and select the winning team (*Team 1 Won* or *Team 2 Won*).
3. **Next Rounds:** Click **« ➡️ Generate Round X (Up / Down) »** to automatically calculate the next matchups.
4. **End of Session:** Click **« 📥 Download Schedule (PDF) »** to export or print the full results sheet.

### 3. Automatic Rotation Rules
* **Court Hierarchy:** **Court 1** is the top court; the highest-numbered court (2, 3, or 4) is the bottom court.
* **Moving Up & Down:** The winning team moves up toward Court 1 (or stays on Court 1). The losing team moves down toward the bottom court.
* **Automatic Partner Split:** Whenever two players move courts together (or stay on Court 1), they are split and play **against each other** in the next round.
* **Fair Bench Rotation:** When substitutes are present, losers from the bottom court move to the bench and resting players enter the bottom court first.

### 4. Managing the Permanent Player List
* **In the App:** Click **« 🔒 Padel Lunes Player List Management »**, enter the admin code `admin`, then add or remove players.
* **Permanent Save on GitHub:** Edit `players_padel_lunes.txt` (one name per line) directly in your `padel-lunes` GitHub repository.
""",
        "guide_pdf_sections": [
            ("1. Start a Session (Settings)", [
                "- Language & Time : Choose the language (Francais, English, Espanol), date, and start time.",
                "- Courts & Duration : Select the number of courts (1 to 4), total rental time (1h30 or 2h00), and match duration (20 or 30 min).",
                "- Present Players : Select today's players from the dropdown menu on the right.",
                "- Optional (Exclusions) : Force a player onto the bench for a specific round (late arrival or early leave)."
            ]),
            ("2. Running Rounds (King of the Court)", [
                "1. Round 1 (Draw) : Click 'Random Draw (Round 1)' to randomly create initial teams and bench.",
                "2. End of Matches : Under each court, choose the winning team in 'Match result'.",
                "3. Next Rounds : Click 'Generate Round' to automatically calculate the next matches.",
                "4. End of Session : Click 'Download Schedule (PDF)' to export the full schedule."
            ]),
            ("3. Automatic Rotation Rules", [
                "- Court Hierarchy : Court 1 is the top court; the last court (2, 3, or 4) is the bottom court.",
                "- Moving Up & Down : Winners move up toward Court 1 (or stay on Court 1). Losers move down.",
                "- Partner Split : Whenever two players change courts together, they play against each other in the next round.",
                "- Bench Rotation : Bottom court losers move to the bench and resting players enter the bottom court first."
            ]),
            ("4. Managing the Permanent Player List", [
                "- In the App : Open 'Padel Lunes Player List Management', enter code admin, then add/remove players.",
                "- On GitHub : Edit players_padel_lunes.txt (one name per line) for permanent storage."
            ])
        ],
        "config_title": "### ⚙️ Session Settings",
        "lang_select": "Choose language:",
        "session_date": "Session date:",
        "start_time": "Start time:",
        "courts_available": "Number of available courts (1 = Top):",
        "rental_time": "Total rental time:",
        "match_duration": "Match duration:",
        "player_management": "🔒 Padel Lunes Player List Management ({})",
        "player_management_unlocked": "🔓 Padel Lunes Player List Management ({})",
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
        "pdf_title": "PADEL LUNES - {}",
        "pdf_time": "Time",
        "pdf_court": "Court {}",
        "pdf_bench": "Resting players",
        "pdf_tour": "ROUND",
        "btn_generate": "🎲 Random Draw (Round 1)",
        "btn_next_round": "➡️ Generate Round {} (Up / Down)",
        "btn_reset": "🔄 Reset Draws",
        "btn_download": "📥 Download Schedule (PDF)",
        "pdf_filename": "Padel_Lunes_Schedule.pdf",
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
        "logo_info": "💡 Place 'logo.png' in Downloads.",
        "memory_expander": "🧠 Memory: Last 3 Dates, All Sessions & Future Date",
        "last_3_title": "🕒 Last 3 dates",
        "future_date_title": "⏭️ Planned future date",
        "all_sessions_title": "📚 All saved sessions ({})",
        "future_date_input": "Next scheduled date:",
        "future_time_input": "Scheduled time:",
        "future_players_input": "Planned players:",
        "save_future_btn": "📌 Save future date",
        "load_future_btn": "🚀 Load future date into session",
        "save_current_btn": "💾 Save current session",
        "load_session_btn": "📂 Load",
        "delete_session_btn": "🗑️",
        "no_past_sessions": "No saved sessions yet.",
        "no_future_session": "No future date saved yet."
    },
    "Español": {
        "subtitle": "Gestor de Partidos (Sube y Baja Individual)",
        "guide_expander": "📖 Manual de uso de la aplicación (Français / English / Español)",
        "guide_download_btn": "📥 Descargar Manual de Uso (PDF - Español)",
        "guide_pdf_filename": "Manual_Uso_Padel_Lunes_ES.pdf",
        "guide_md": """
### 1. Iniciar una sesión (Configuración)
* **Idioma y horario:** Elige el idioma (Français, English, Español), la fecha y la hora de inicio.
* **Pistas y duración:** Selecciona el número de pistas (**1 a 4**), el tiempo total de alquiler (1h30 o 2h00) y la duración de cada partido (20 o 30 min).
* **Jugadores presentes:** Selecciona a todos los participantes de hoy en el menú desplegable de la derecha.
* *Opcional — Exclusiones:* Abre la sección de exclusión para dejar a un jugador en descanso forzado en una ronda concreta (llegada tarde o salida anticipada).

### 2. Desarrollo de las rondas (Sube y Baja)
1. **Ronda 1 (Sorteo):** Haz clic en **« 🎲 Sorteo Inicial (Ronda 1) »** para crear aleatoriamente los equipos y el banquillo del primer partido.
2. **Fin de los partidos:** Debajo de cada pista, abre **« Resultado del partido »** y selecciona el equipo ganador (*Equipo 1 Ganó* o *Equipo 2 Ganó*).
3. **Siguientes rondas:** Haz clic en **« ➡️ Generar Ronda X (Sube / Baja) »** para calcular automáticamente los nuevos partidos.
4. **Fin de sesión:** Haz clic en **« 📥 Descargar Horario (PDF) »** para exportar o imprimir la hoja completa de resultados.

### 3. Reglas automáticas de rotación
* **Jerarquía de pistas:** La **Pista 1** es la pista superior (principal); la última pista (2, 3 o 4) es la pista inferior.
* **Subida y bajada:** El equipo ganador sube hacia la Pista 1 (o se mantiene en ella). El equipo perdedor baja hacia la pista inferior.
* **Separación sistemática de parejas:** Cuando dos jugadores cambian de pista juntos (o se mantienen en la Pista 1), se separan y juegan **uno contra el otro** en la siguiente ronda.
* **Gestión equitativa del banquillo:** Si hay suplentes, los perdedores de la pista inferior pasan al banquillo y los jugadores en descanso entran primero en esa pista.

### 4. Gestión de la lista permanente de jugadores
* **En la aplicación:** Haz clic en **« 🔒 Gestión de la Lista Padel Lunes »**, introduce el código `admin`, y añade o elimina jugadores.
* **Guardado definitivo en GitHub:** Edita directamente el archivo `players_padel_lunes.txt` (un nombre por línea) en tu repositorio `padel-lunes`.
""",
        "guide_pdf_sections": [
            ("1. Iniciar una sesion (Configuracion)", [
                "- Idioma y horario : Elige el idioma (Francais, English, Espanol), la fecha y la hora de inicio.",
                "- Pistas y duracion : Selecciona el numero de pistas (1 a 4), el tiempo total (1h30 o 2h00) y la duracion (20 o 30 min).",
                "- Jugadores presentes : Selecciona a los participantes de hoy en el menu desplegable de la derecha.",
                "- Opcional (Exclusiones) : Deja a un jugador en descanso forzado en una ronda concreta."
            ]),
            ("2. Desarrollo de las rondas (Sube y Baja)", [
                "1. Ronda 1 (Sorteo) : Haz clic en 'Sorteo Inicial (Ronda 1)' para crear equipos y banquillo al azar.",
                "2. Fin de los partidos : Debajo de cada pista, elige el equipo ganador en 'Resultado del partido'.",
                "3. Siguientes rondas : Haz clic en 'Generar Ronda' para calcular automaticamente los nuevos partidos.",
                "4. Fin de sesion : Haz clic en 'Descargar Horario (PDF)' para exportar la hoja completa."
            ]),
            ("3. Reglas automaticas de rotacion", [
                "- Jerarquia : La Pista 1 es la pista superior ; la ultima pista (2, 3 o 4) es la pista inferior.",
                "- Subida y bajada : El equipo ganador sube hacia la Pista 1 (o se queda en ella). El equipo perdedor baja.",
                "- Separacion de parejas : Cuando dos jugadores cambian de pista juntos, juegan uno contra el otro en la siguiente ronda.",
                "- Gestion del banquillo : Los perdedores de la pista inferior pasan al banquillo y los descansados entran primero."
            ]),
            ("4. Gestion de la lista permanente de jugadores", [
                "- En la aplicacion : Abre 'Gestion de la Lista Padel Lunes', introduce el codigo admin, y anade/elimina jugadores.",
                "- En GitHub : Edita el archivo players_padel_lunes.txt (un nombre por linea) para guardarlo de forma permanente."
            ])
        ],
        "config_title": "### ⚙️ Configuración de la Sesión",
        "lang_select": "Elegir idioma:",
        "session_date": "Fecha de la sesión:",
        "start_time": "Hora de inicio:",
        "courts_available": "Número de pistas disponibles (1 = Superior):",
        "rental_time": "Tiempo total de alquiler:",
        "match_duration": "Duración de un partido:",
        "player_management": "🔒 Gestión de la Lista Padel Lunes ({})",
        "player_management_unlocked": "🔓 Gestión de la Lista Padel Lunes ({})",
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
        "pdf_title": "PADEL LUNES - {}",
        "pdf_time": "Hora",
        "pdf_court": "Pista {}",
        "pdf_bench": "Jugadores en descanso",
        "pdf_tour": "RONDA",
        "btn_generate": "🎲 Sorteo Inicial (Ronda 1)",
        "btn_next_round": "➡️ Generar Ronda {} (Sube / Baja)",
        "btn_reset": "🔄 Reiniciar Sorteos",
        "btn_download": "📥 Descargar Horario (PDF)",
        "pdf_filename": "Horario_Padel_Lunes.pdf",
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
        "logo_info": "💡 Coloca 'logo.png' en Descargas.",
        "memory_expander": "🧠 Memoria: Últimas 3 Fechas, Todas las Sesiones y Fecha Futura",
        "last_3_title": "🕒 Las 3 últimas fechas",
        "future_date_title": "⏭️ Próxima fecha planificada",
        "all_sessions_title": "📚 Todas las sesiones guardadas ({})",
        "future_date_input": "Próxima fecha prevista:",
        "future_time_input": "Hora prevista:",
        "future_players_input": "Jugadores previstos:",
        "save_future_btn": "📌 Guardar fecha futura",
        "load_future_btn": "🚀 Cargar fecha futura en la sesión",
        "save_current_btn": "💾 Guardar sesión actual",
        "load_session_btn": "📂 Cargar",
        "delete_session_btn": "🗑️",
        "no_past_sessions": "No hay sesiones guardadas todavía.",
        "no_future_session": "No hay fecha futura guardada todavía."
    }
}

def encode_latin1(text):
    return text.encode("latin-1", "replace").decode("latin-1")

def generate_guide_pdf(lang_key):
    """Génère le PDF du mode d'emploi dans la langue sélectionnée."""
    t = LANGUAGES[lang_key]
    filename = t["guide_pdf_filename"]
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_fill_color(30, 58, 138)
    pdf.rect(10, 10, 190, 22, style="F")
    pdf.set_xy(14, 13)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, encode_latin1(f"PADEL LUNES - {lang_key.upper()}"), ln=True)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, encode_latin1(t["subtitle"]), ln=True)
    pdf.ln(8)

    for section_title, bullets in t["guide_pdf_sections"]:
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(30, 58, 138)
        pdf.cell(0, 8, encode_latin1(section_title), ln=True)
        pdf.set_draw_color(59, 130, 246)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(31, 41, 55)
        for b in bullets:
            pdf.multi_cell(0, 5.5, encode_latin1(b))
            pdf.ln(1)
        pdf.ln(3)

    pdf.output(filename)
    return filename

# --- GESTION DE LA MÉMOIRE DES SESSIONS & FUTURE DATE ---
MEMORY_FILE = "sessions_history_padel_lunes.json"

def load_memory():
    default_mem = {
        "sessions": [],
        "future_session": None
    }
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return {
                        "sessions": data.get("sessions", []),
                        "future_session": data.get("future_session", None)
                    }
        except Exception:
            pass
    return default_mem

def save_memory(mem_data):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(mem_data, f, ensure_ascii=False, indent=2)

def upsert_session_in_memory(session_obj):
    mem = st.session_state.memory
    sessions = [s for s in mem["sessions"] if s.get("id") != session_obj["id"]]
    sessions.append(session_obj)
    sessions.sort(key=lambda s: (s.get("date_iso", ""), s.get("time_str", ""), s.get("updated_at", "")), reverse=True)
    mem["sessions"] = sessions
    save_memory(mem)

# --- INITIALISATION DE LA LANGUE, ADMIN ET MÉMOIRE ---
if "lang" not in st.session_state:
    st.session_state.lang = "Français"

if "admin_unlocked" not in st.session_state:
    st.session_state.admin_unlocked = False

if "memory" not in st.session_state:
    st.session_state.memory = load_memory()

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None

if "pending_session_load" not in st.session_state:
    st.session_state.pending_session_load = None

if "pending_future_load" not in st.session_state:
    st.session_state.pending_future_load = None

# --- GESTION DU FICHIER DE SAUVEGARDE DES JOUEURS ---
DB_FILE = "players_padel_lunes.txt"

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

# --- APPLICATION DES CHARGEMENTS EN ATTENTE AVANT L'INSTANCIATION DES WIDGETS ---
if st.session_state.pending_future_load is not None:
    fut = st.session_state.pending_future_load
    st.session_state["di_session_date"] = fut["date_val"]
    st.session_state["ti_start_time"] = fut["time_val"]
    st.session_state["ms_players_today"] = [p for p in fut["players"] if p in st.session_state.players]
    st.session_state["sb_court_count"] = fut["court_count"]
    st.session_state["sb_total_time"] = fut["total_time_str"]
    st.session_state["sb_match_time"] = fut["match_time"]
    st.session_state.rounds_results = []
    st.session_state.bench_stats = {}
    st.session_state.current_session_id = f"{fut['date_val'].isoformat()}_{fut['time_val'].strftime('%H%M')}"
    st.session_state.pending_future_load = None

if st.session_state.pending_session_load is not None:
    s = st.session_state.pending_session_load
    try:
        st.session_state["di_session_date"] = date.fromisoformat(s["date_iso"])
    except Exception:
        pass
    try:
        st.session_state["ti_start_time"] = datetime.strptime(s["time_str"], "%H:%M").time()
    except Exception:
        pass
    st.session_state["ms_players_today"] = [p for p in s.get("players", []) if p in st.session_state.players]
    if s.get("court_count") in [1, 2, 3, 4]:
        st.session_state["sb_court_count"] = s["court_count"]
    if s.get("total_time") == 120:
        st.session_state["sb_total_time"] = "2h00 (120 min)"
    elif s.get("total_time") == 90:
        st.session_state["sb_total_time"] = "1h30 (90 min)"
    if s.get("match_time") in [20, 30]:
        st.session_state["sb_match_time"] = s["match_time"]

    for r_k, excl_list in s.get("exclusions", {}).items():
        st.session_state[f"excl_round_{r_k}"] = [p for p in excl_list if p in st.session_state.players]

    st.session_state.rounds_results = list(s.get("rounds", []))
    st.session_state.bench_stats = dict(s.get("bench_stats", {}))
    st.session_state.current_session_id = s.get("id")
    st.session_state.pending_session_load = None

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
    st.title("Padel Lunes")
    st.subheader(LANGUAGES[st.session_state.lang]["subtitle"])

# --- RUBRIQUE MODE D'EMPLOI MULTILINGUE INTÉGRÉ ---
t_guide = LANGUAGES[st.session_state.lang]
with st.expander(t_guide["guide_expander"], expanded=False):
    st.markdown(t_guide["guide_md"])
    col_g1, col_g2, col_g3 = st.columns(3)
    with col_g1:
        pdf_fr = generate_guide_pdf("Français")
        with open(pdf_fr, "rb") as f:
            st.download_button(
                label=LANGUAGES["Français"]["guide_download_btn"],
                data=f,
                file_name=LANGUAGES["Français"]["guide_pdf_filename"],
                mime="application/pdf",
                use_container_width=True,
                key="dl_guide_fr"
            )
    with col_g2:
        pdf_en = generate_guide_pdf("English")
        with open(pdf_en, "rb") as f:
            st.download_button(
                label=LANGUAGES["English"]["guide_download_btn"],
                data=f,
                file_name=LANGUAGES["English"]["guide_pdf_filename"],
                mime="application/pdf",
                use_container_width=True,
                key="dl_guide_en"
            )
    with col_g3:
        pdf_es = generate_guide_pdf("Español")
        with open(pdf_es, "rb") as f:
            st.download_button(
                label=LANGUAGES["Español"]["guide_download_btn"],
                data=f,
                file_name=LANGUAGES["Español"]["guide_pdf_filename"],
                mime="application/pdf",
                use_container_width=True,
                key="dl_guide_es"
            )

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
        session_date = st.date_input(t["session_date"], value=st.session_state.get("di_session_date", datetime.today().date()), format="DD/MM/YYYY", key="di_session_date")
    with col_d2:
        start_time = st.time_input(t["start_time"], value=st.session_state.get("ti_start_time", datetime.strptime("09:00", "%H:%M").time()), step=600, key="ti_start_time")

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
    current_selected = [p for p in st.session_state.get("ms_players_today", []) if p in st.session_state.players]

    selected_players = st.multiselect(
        t["select_today"].format(len(current_selected)),
        options=sorted(st.session_state.players),
        default=current_selected,
        placeholder=t["select_placeholder"],
        key="ms_players_today"
    )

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

def persist_current_session():
    """Enregistre la session courante dans la mémoire globale."""
    if not st.session_state.current_session_id:
        st.session_state.current_session_id = f"{session_date.isoformat()}_{start_time.strftime('%H%M')}"

    total_rounds_count = total_time // match_time
    exclusions_snapshot = {
        str(r): list(excluded_by_round.get(r, []))
        for r in range(1, total_rounds_count + 1)
    }

    session_obj = {
        "id": st.session_state.current_session_id,
        "date_iso": session_date.isoformat(),
        "date_str": session_date.strftime("%d/%m/%Y"),
        "time_str": start_time.strftime("%H:%M"),
        "court_count": court_count,
        "total_time": total_time,
        "match_time": match_time,
        "players": list(selected_players),
        "exclusions": exclusions_snapshot,
        "rounds": st.session_state.rounds_results,
        "bench_stats": st.session_state.bench_stats,
        "updated_at": datetime.now().isoformat()
    }
    upsert_session_in_memory(session_obj)

# --- MÉMOIRE : 3 DERNIÈRES DATES, TOUTES LES SESSIONS & FUTURE DATE ---
t = LANGUAGES[st.session_state.lang]
with st.expander(t["memory_expander"], expanded=True):
    col_m1, col_m2 = st.columns([1.15, 1.35])

    with col_m1:
        st.markdown(f"#### {t['last_3_title']}")
        all_sessions = st.session_state.memory.get("sessions", [])
        last_3_sessions = all_sessions[:3]

        if not last_3_sessions:
            st.info(t["no_past_sessions"])
        else:
            for s in last_3_sessions:
                p_list = s.get("players", [])
                rounds_cnt = len(s.get("rounds", []))
                st.markdown(f"""
                <div class='history-box'>
                    <b>📅 {s.get('date_str', '')}</b> — ⏰ {s.get('time_str', '')} | 🎾 {s.get('court_count', 2)} terrain(s) | 🔄 {rounds_cnt} tour(s)<br>
                    <small>👥 {len(p_list)} joueur(s) : {', '.join(p_list) if p_list else '-'}</small>
                </div>
                """, unsafe_allow_html=True)

        st.markdown(f"#### {t['future_date_title']}")
        future_data = st.session_state.memory.get("future_session")

        default_future_date = date.today() + timedelta(days=7)
        default_future_time = time(9, 0)
        default_future_players = list(selected_players)

        if future_data:
            try:
                default_future_date = date.fromisoformat(future_data["date_iso"])
            except Exception:
                pass
            try:
                default_future_time = datetime.strptime(future_data["time_str"], "%H:%M").time()
            except Exception:
                pass
            default_future_players = [p for p in future_data.get("players", []) if p in st.session_state.players]

        col_f1, col_f2 = st.columns(2)
        with col_f1:
            fut_date_val = st.date_input(t["future_date_input"], value=default_future_date, format="DD/MM/YYYY", key="fut_date_input")
        with col_f2:
            fut_time_val = st.time_input(t["future_time_input"], value=default_future_time, step=600, key="fut_time_input")

        fut_players_val = st.multiselect(
            t["future_players_input"],
            options=sorted(st.session_state.players),
            default=default_future_players,
            key="fut_players_input"
        )

        col_fb1, col_fb2 = st.columns(2)
        with col_fb1:
            if st.button(t["save_future_btn"], use_container_width=True, key="btn_save_future"):
                total_r_fut = total_time // match_time
                fut_excl = {str(r): list(excluded_by_round.get(r, [])) for r in range(1, total_r_fut + 1)}
                st.session_state.memory["future_session"] = {
                    "date_iso": fut_date_val.isoformat(),
                    "date_str": fut_date_val.strftime("%d/%m/%Y"),
                    "time_str": fut_time_val.strftime("%H:%M"),
                    "court_count": court_count,
                    "total_time": total_time,
                    "match_time": match_time,
                    "players": list(fut_players_val),
                    "exclusions": fut_excl
                }
                save_memory(st.session_state.memory)
                st.rerun()

        with col_fb2:
            if st.button(t["load_future_btn"], use_container_width=True, type="primary", key="btn_load_future"):
                st.session_state.pending_future_load = {
                    "date_val": fut_date_val,
                    "time_val": fut_time_val,
                    "players": list(fut_players_val),
                    "court_count": court_count,
                    "total_time_str": total_time_str,
                    "match_time": match_time
                }
                st.rerun()

        if future_data:
            f_players = future_data.get("players", [])
            st.markdown(f"""
            <div class='future-box'>
                <b>⏭️ {future_data.get('date_str', '')}</b> — ⏰ {future_data.get('time_str', '')}<br>
                <small>👥 {len(f_players)} joueur(s) : {', '.join(f_players) if f_players else '-'}</small>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.caption(t["no_future_session"])

    with col_m2:
        st.markdown(f"#### {t['all_sessions_title'].format(len(all_sessions))}")
        if st.button(t["save_current_btn"], use_container_width=True, key="btn_save_current_session"):
            persist_current_session()
            st.rerun()

        if not all_sessions:
            st.info(t["no_past_sessions"])
        else:
            for s in all_sessions:
                s_id = s.get("id", "")
                p_list = s.get("players", [])
                rounds_cnt = len(s.get("rounds", []))
                c_info, c_load, c_del = st.columns([4.5, 1.3, 0.8])
                with c_info:
                    st.markdown(
                        f"**📅 {s.get('date_str', '')}** ({s.get('time_str', '')}) — "
                        f"🎾 {s.get('court_count', 2)}T · 🔄 {rounds_cnt} tour(s) · 👥 {len(p_list)}J"
                    )
                with c_load:
                    if st.button(t["load_session_btn"], key=f"load_sess_{s_id}", use_container_width=True):
                        st.session_state.pending_session_load = s
                        st.rerun()
                with c_del:
                    if st.button(t["delete_session_btn"], key=f"del_sess_{s_id}", use_container_width=True):
                        st.session_state.memory["sessions"] = [item for item in st.session_state.memory["sessions"] if item.get("id") != s_id]
                        save_memory(st.session_state.memory)
                        st.rerun()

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

    st.session_state.current_session_id = f"{session_date.isoformat()}_{start_time.strftime('%H%M')}"
    st.session_state.rounds_results = [{
        "round_num": 1,
        "time_str": round_time_str,
        "duration_str": f"{match_time} min",
        "courts": courts_r1,
        "bench": bench_r1
    }]
    st.session_state.bench_stats = bench_stats
    persist_current_session()

def split_players_into_opposing_teams(players_on_court, prev_teams, prev_court_by_player, current_court):
    """
    Pour 4 joueurs présents sur `current_court` :
    - Sépare obligatoirement les coéquipiers du tour précédent (aucune équipe du tour précédent n'est reformée).
    - Sépare obligatoirement deux joueurs qui viennent du même terrain précédent.
    """
    p0, p1, p2, p3 = players_on_court[0], players_on_court[1], players_on_court[2], players_on_court[3]

    partitions = [
        ([p0, p1], [p2, p3]),
        ([p0, p2], [p1, p3]),
        ([p0, p3], [p1, p2])
    ]

    prev_team_sets = [frozenset(p.strip() for p in pair) for pair in prev_teams if len(pair) == 2]

    valid_partitions = []
    for t1, t2 in partitions:
        set_t1 = frozenset(p.strip() for p in t1)
        set_t2 = frozenset(p.strip() for p in t2)

        if set_t1 in prev_team_sets or set_t2 in prev_team_sets:
            continue

        c_t1_0 = prev_court_by_player.get(t1[0].strip())
        c_t1_1 = prev_court_by_player.get(t1[1].strip())
        c_t2_0 = prev_court_by_player.get(t2[0].strip())
        c_t2_1 = prev_court_by_player.get(t2[1].strip())

        same_origin_in_team = (
            (c_t1_0 is not None and c_t1_0 == c_t1_1) or
            (c_t2_0 is not None and c_t2_0 == c_t2_1)
        )
        valid_partitions.append((same_origin_in_team, t1, t2))

    if valid_partitions:
        random.shuffle(valid_partitions)
        valid_partitions.sort(key=lambda item: 1 if item[0] else 0)
        return valid_partitions[0][1], valid_partitions[0][2]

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

    for c in last_round["courts"]:
        if c.get("winner") not in ["t1", "t2"]:
            st.error(t["error_missing_results"].format(last_round["round_num"]))
            return

    forced_bench = set(excluded_by_round.get(next_r_num, []))
    if len(selected_players) - len(forced_bench) < players_needed:
        st.error(t["error_too_many_excluded"].format(next_r_num, len(forced_bench), len(selected_players) - len(forced_bench), players_needed))
        return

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

    court_players = {c: [] for c in range(1, num_courts + 1)}

    for c_num in range(1, num_courts + 1):
        target_win = max(1, c_num - 1)
        court_players[target_win].extend(winners[c_num])

        if c_num < num_courts:
            court_players[c_num + 1].extend(losers[c_num])

    bottom_losers = losers[num_courts]
    prev_bench = last_round["bench"]
    bench_stats = st.session_state.bench_stats.copy()

    if len(selected_players) == players_needed and not forced_bench:
        court_players[num_courts].extend(bottom_losers)
        new_bench = []
    else:
        for c_num in range(1, num_courts + 1):
            court_players[c_num] = [p for p in court_players[c_num] if p not in forced_bench]

        already_assigned = {p for plist in court_players.values() for p in plist}
        pool_candidates = [p for p in (prev_bench + bottom_losers + selected_players) if p not in forced_bench and p not in already_assigned]
        unique_candidates = list(dict.fromkeys(pool_candidates))

        random.shuffle(unique_candidates)
        unique_candidates.sort(key=lambda p: (0 if p in prev_bench else 1, -bench_stats.get(p, 0)))

        for c_num in range(1, num_courts + 1):
            while len(court_players[c_num]) < 4 and unique_candidates:
                court_players[c_num].append(unique_candidates.pop(0))

        new_bench = sorted(list(forced_bench) + unique_candidates)

    for p in new_bench:
        bench_stats[p] = bench_stats.get(p, 0) + 1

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
    persist_current_session()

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

                options_res = [t["pending_option"], t["win_t1"], t["win_t2"]]
                current_idx = 0
                if c.get("winner") == "t1":
                    current_idx = 1
                elif c.get("winner") == "t2":
                    current_idx = 2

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
                    persist_current_session()
                    st.rerun()

        if r['bench']:
            st.markdown(f"<div class='bench-card'>{t['bench_label']}{', '.join(r['bench'])}</div>", unsafe_allow_html=True)

    current_round_count = len(st.session_state.rounds_results)
    if current_round_count < max_rounds:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(t["btn_next_round"].format(current_round_count + 1), use_container_width=True, type="primary", key="btn_generate_next"):
            generate_next_round()
            st.rerun()
    else:
        st.success(t["max_rounds_reached"].format(max_rounds))