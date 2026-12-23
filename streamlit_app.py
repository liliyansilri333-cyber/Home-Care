import sqlite3
from datetime import date
import pandas as pd
import streamlit as st

DB = "homecare.db"

st.set_page_config(page_title="HomeCare", page_icon="🏠", layout="wide")

def db():
    return sqlite3.connect(DB, check_same_thread=False)

def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL, prenom TEXT NOT NULL, age INTEGER,
            telephone TEXT, adresse TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS visites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL, date_visite TEXT NOT NULL,
            soins TEXT NOT NULL, observations TEXT DEFAULT '')""")
        c.commit()

def patient_choices():
    with db() as c:
        return c.execute("SELECT id, nom, prenom FROM patients ORDER BY nom, prenom").fetchall()

def patients_table(search=""):
    with db() as c:
        return pd.read_sql_query("""
            SELECT id AS 'N°', nom AS 'Nom', prenom AS 'Prénom',
                   age AS 'Âge', telephone AS 'Téléphone', adresse AS 'Adresse'
            FROM patients WHERE nom LIKE ? OR prenom LIKE ?
            ORDER BY nom, prenom
        """, c, params=(f"%{search}%", f"%{search}%"))

def history_table(pid):
    with db() as c:
        return pd.read_sql_query("""
            SELECT date_visite AS 'Date', soins AS 'Soins / activités',
                   observations AS 'Observations'
            FROM visites WHERE patient_id = ?
            ORDER BY date_visite DESC, id DESC
        """, c, params=(int(pid),))

init_db()

st.title("🏠 HomeCare")
st.subheader("Suivi des patients à domicile")
st.info("Prototype universitaire : utilisez uniquement des données fictives. Ne saisissez aucune vraie donnée médicale ou personnelle.")

tab1, tab2 = st.tabs(["👤 Patients", "🏥 Visites à domicile"])

with tab1:
    st.header("Ajouter un patient")
    with st.form("add_patient", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nom = st.text_input("Nom *")
            prenom = st.text_input("Prénom *")
            age = st.number_input("Âge (0 = non renseigné)", min_value=0, max_value=120, step=1)
        with col2:
            telephone = st.text_input("Téléphone (facultatif)")
            adresse = st.text_input("Adresse (facultatif)")
        add = st.form_submit_button("➕ Ajouter le patient", type="primary")

    if add:
        if not nom.strip() or not prenom.strip():
            st.error("Le nom et le prénom sont obligatoires.")
        else:
            with db() as c:
                c.execute("INSERT INTO patients(nom, prenom, age, telephone, adresse) VALUES (?, ?, ?, ?, ?)",
                          (nom.strip(), prenom.strip(), None if age == 0 else int(age),
                           telephone.strip(), adresse.strip()))
                c.commit()
            st.success("Patient ajouté.")
            st.rerun()

    st.divider()
    st.header("Liste des patients")
    search = st.text_input("Rechercher par nom ou prénom")
    st.dataframe(patients_table(search), use_container_width=True, hide_index=True)

    choices = patient_choices()
    if choices:
        st.subheader("Supprimer un patient")
        labels = {f"{n} {p} (N° {pid})": pid for pid, n, p in choices}
        chosen = st.selectbox("Dossier à supprimer", list(labels.keys()))
        confirm = st.checkbox("Je confirme la suppression du dossier et de ses visites.")
        if st.button("🗑️ Supprimer", disabled=not confirm):
            pid = labels[chosen]
            with db() as c:
                c.execute("DELETE FROM visites WHERE patient_id = ?", (pid,))
                c.execute("DELETE FROM patients WHERE id = ?", (pid,))
                c.commit()
            st.success("Dossier supprimé.")
            st.rerun()

with tab2:
    st.header("Enregistrer une visite")
    choices = patient_choices()
    if not choices:
        st.warning("Ajoutez d'abord un patient dans l'onglet Patients.")
    else:
        labels = {f"{n} {p} (N° {pid})": pid for pid, n, p in choices}
        chosen = st.selectbox("Sélectionner un patient", list(labels.keys()), key="visit_patient")
        pid = labels[chosen]

        with st.form("add_visit", clear_on_submit=True):
            visit_date = st.date_input("Date de la visite", value=date.today())
            soins = st.text_area("Soins ou activités réalisés *")
            observations = st.text_area("Observations et évolution")
            save = st.form_submit_button("💾 Enregistrer la visite", type="primary")

        if save:
            if not soins.strip():
                st.error("La description des soins est obligatoire.")
            else:
                with db() as c:
                    c.execute("INSERT INTO visites(patient_id, date_visite, soins, observations) VALUES (?, ?, ?, ?)",
                              (pid, visit_date.isoformat(), soins.strip(), observations.strip()))
                    c.commit()
                st.success("Visite enregistrée.")
                st.rerun()

        st.divider()
        st.header("Historique des visites")
        hist = history_table(pid)
        if hist.empty:
            st.caption("Aucune visite enregistrée pour ce patient.")
        else:
            st.dataframe(hist, use_container_width=True, hide_index=True)

st.divider()
st.caption("HomeCare — démonstration pédagogique avec données fictives uniquement.")
