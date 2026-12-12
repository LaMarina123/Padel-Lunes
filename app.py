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
            pdf.multi_cell(0, 5.5, encode