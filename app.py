import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime

# Configuration de la page
st.set_page_config(
    page_title=" COLLECTE DE DONNEES DE VENTE ",
    page_icon="(✌️)",
    layout="wide"
)

# Fichier de données
DATA_FILE = 'data/data.csv'

# Chargement des données
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        return pd.DataFrame(columns=[
            'Date', 'Produit', 'Prix (FCFA)', 'Quantité',
            'Âge client', 'Zone', 'Chiffre d\'affaires'
        ])

# Sauvegarde
def save_data(data):
    os.makedirs('data', exist_ok=True)
    data.to_csv(DATA_FILE, index=False)

# Charger les données
if 'df' not in st.session_state:
    st.session_state.df = load_data()

quartier = [
    "Centre-ville",
    "Bastos",
    "Mvog-Mbi",
    "Essos",
    "Omnisports",
    "Tsinga",
    "Elig-Essono",
    "Nkoabang",
    "Biteng",
    "Ngoa Ekélé",
    "Ekounou",
    "Mokolo",
    "Nsimeyon",
    "Jouvance",
    "Damas",
    "Simbock",
    "Etoudi",
    "Odza",
    "Mvan",
    "Essomba",
    "Marché centrale",
    "Biyem-Assi",
    "Meleng",
    "Accacia",
]

st.title(" COLLECTE DE DONNEES DE VENTE")

with st.expander(" NOUVELLE VENTE ", expanded=True):
    with st.form("data_form"):
        col1, col2 = st.columns(2)
        with col1:
            produit = st.text_input("Produit", placeholder="Ex: Ordinateur portable")
            prix = st.number_input("Prix (FCFA)", min_value=0.0, step=1000.0)
            quantite = st.number_input("Quantité", min_value=1, step=1)
        with col2:
            age = st.number_input("Âge du client", min_value=1, max_value=120)
            zone = st.selectbox("Zone", quartier)
        accept = st.checkbox("J'accepte les conditions d'utilisation")
        submitted = st.form_submit_button("Valider et enregistrer")

        if submitted:
            if not accept:
                st.error("Veuillez accepter les conditions d'utilisation.")
            elif not produit.strip():
                st.error("Le nom du produit est requis.")
            elif prix <= 0:
                st.error("Le prix doit être supérieur à 0.")
            elif quantite <= 0:
                st.error("La quantité doit être supérieure à 0.")
            else:
                ca = prix * quantite
                nouvelle_ligne = pd.DataFrame([{
                    'Produit': produit,
                    'Prix (FCFA)': prix,
                    'Quantité': quantite,
                    'Âge client': age,
                    'Zone': zone,
                    'Chiffre d\'affaires': ca,
                    'Date': datetime.now().strftime("%d/%m/%Y %H:%M")
                }])
                st.session_state.df = pd.concat([st.session_state.df, nouvelle_ligne], ignore_index=True)
                save_data(st.session_state.df)
                st.success(f"| Enregistré – Chiffre Affaire (CA) : {ca:,.0f} FCFA")
                st.rerun()


st.subheader(" Données récentes")
if not st.session_state.df.empty:
    # Afficher les 5 dernières lignes (triées par date décroissante)
    df_display = st.session_state.df.sort_values('Date', ascending=False).head(5)
    st.dataframe(df_display, use_container_width=True, hide_index=True)

    # Bouton pour voir toutes les données
    if st.button("Voir toutes les données"):
        st.dataframe(st.session_state.df.sort_values('Date', ascending=False), use_container_width=True, hide_index=True)
else:
    st.info("Aucune donnée pour le moment.")

with st.expander(" Analyses & Graphiques "):
    if not st.session_state.df.empty:
        st.subheader(" Analyses & Graphiques")

        # Ligne 1 : deux graphiques côte à côte
        col_left, col_right = st.columns(2)

        with col_left:
            # Chiffre d'affaires par zone (barres verticales)
            st.markdown("#### Chiffre d’affaires par zone")
            zone_ca = st.session_state.df.groupby('Zone')['Chiffre d\'affaires'].sum().reset_index()
            fig_zone = px.bar(zone_ca, x='Zone', y='Chiffre d\'affaires',
                            text_auto='.0s', color='Zone',
                            labels={'Chiffre d\'affaires': 'CA (FCFA)'})
            fig_zone.update_traces(texttemplate='%{y:,.0f} FCFA', textposition='outside')
            st.plotly_chart(fig_zone, use_container_width=True)

        with col_right:
            # Répartition par tranche d'âge (camembert avec pourcentages)
            st.markdown("#### Répartition par tranche d’âge")
            bins = [0, 18, 26, 36, 51, 200]
            labels = ['<18 ans', '18-25 ans', '26-35 ans', '36-50 ans', '> 50 ans']
            df_analysis = st.session_state.df.copy()
            # Conversion explicite en numérique
            df_analysis['Âge client'] = pd.to_numeric(df_analysis['Âge client'], errors='coerce').fillna(0).astype(int)
            df_analysis['Tranche âge'] = pd.cut(df_analysis['Âge client'], bins=bins, labels=labels, right=False)
            # Filtrer les valeurs NaN dans les tranches
            df_analysis = df_analysis[df_analysis['Tranche âge'].notna()]
            age_counts = df_analysis['Tranche âge'].value_counts().reset_index()
            age_counts.columns = ['Tranche', 'Nombre']
            fig_pie = px.pie(age_counts, values='Nombre', names='Tranche', hole=0.3)
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)

        # Évolution temporelle (courbe)
        st.markdown("#### Évolution des ventes dans le temps")
        df_analysis = st.session_state.df.copy()
        df_analysis['Date_parsed'] = pd.to_datetime(df_analysis['Date'], format="%d/%m/%Y %H:%M", errors='coerce')
        daily_ca = df_analysis.groupby(df_analysis['Date_parsed'].dt.date)['Chiffre d\'affaires'].sum().reset_index()
        daily_ca.columns = ['Date', 'CA']
        fig_line = px.line(daily_ca, x='Date', y='CA', markers=True,
                        labels={'CA': 'Chiffre d\'affaires (FCFA)'})
        fig_line.update_traces(line=dict(width=3), marker=dict(size=8))
        st.plotly_chart(fig_line, use_container_width=True)

        # Top 5 produits par CA (barres horizontales)
        st.markdown("#### Top 5 produits les plus vendus (par CA)")
        top5 = st.session_state.df.groupby('Produit')['Chiffre d\'affaires'].sum().sort_values(ascending=False).head(5).reset_index()
        fig_barh = px.bar(top5, x='Chiffre d\'affaires', y='Produit', orientation='h',
                        text='Chiffre d\'affaires', color='Chiffre d\'affaires',
                        labels={'Chiffre d\'affaires': 'CA (FCFA)'})
        fig_barh.update_traces(texttemplate='%{x:,.0f} FCFA', textposition='outside')
        fig_barh.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_barh, use_container_width=True)

    with st.expander(" Statistiques détaillées", expanded=True):
        st.subheader(" Statistiques détaillées")
        col1, col2, col3 = st.columns(3)
        ca_col = "Chiffre d'affaires"
        with col1:
            st.metric("Total transactions", len(st.session_state.df))
            st.metric("Chiffre Affaire (CA) minimum", f"{st.session_state.df[ca_col].min():,.0f} FCFA")
        with col2:
            st.metric("Chiffre Affaire(CA) maximum", f"{st.session_state.df[ca_col].max():,.0f} FCFA")
            st.metric("Chiffre Affaire(CA) moyen", f"{st.session_state.df[ca_col].mean():,.0f} FCA")
        with col3:
            st.metric("Produits différents", st.session_state.df['Produit'].nunique())
            st.metric("Zones actives", st.session_state.df['Zone'].nunique())

with st.expander(" CONDITIONS D'UTILISATION"):
    st.markdown("""
    **Conditions d'utilisation de l'application**  

    - Les données collectées sont utilisées uniquement dans un cadre académique et de recherche.  
    - **Collecte** : Produit, prix, quantité, âge, zone.  
    - **Utilisation** : Analyses de tendances, études de marché, recherche académique.  
    - **Confidentialité** : Stockage local uniquement, aucune transmission externe.  
                **UNIVERSITE DE YAOUNDE I - INFOMARTIQUE FONDAMENTALE L2 - INF 232**

    En cochant la case d'acceptation dans le formulaire, vous consentez à ces conditions.
                

    *@Copyright 2026 - Harry Lawou Tenkeu Kuate. All rights reserved.* 
    """)