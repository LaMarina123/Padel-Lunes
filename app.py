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
        "pause_unit": "pause(