# Application de Collecte de Données de Vente

Une application Streamlit moderne pour collecter et analyser des données de vente.

## Fonctionnalités

- 📝 Formulaire de saisie des données de vente
- ✅ Validation des données en temps réel
- 💾 Sauvegarde automatique dans un fichier CSV
- 📊 Tableaux de bord avec statistiques et graphiques
- 📈 Analyses par zone, âge des clients, et évolution temporelle
- 📋 Page des conditions d'utilisation

## Installation

1. Créer un environnement virtuel (recommandé) :
```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

2. Installer les dépendances :
```bash
pip install -r requirements.txt
```

## Lancement

```bash
streamlit run streamlit_app.py
```

L'application sera accessible sur http://localhost:8501

## Structure des données

Le fichier `data/data.csv` contient les colonnes suivantes :
- Nom du produit
- Prix (en XAF)
- Quantité
- Âge du client
- Zone (Centre-ville, Bastos, Essos, Omnisports)
- Chiffre d'affaires (calculé automatiquement)
- Date d'enregistrement

## Utilisation

1. Sélectionnez "Collecte de données" dans la barre latérale
2. Remplissez le formulaire avec les informations requises
3. Acceptez les conditions d'utilisation
4. Cliquez sur "Valider et enregistrer"
5. Consultez les statistiques et graphiques générés automatiquement
