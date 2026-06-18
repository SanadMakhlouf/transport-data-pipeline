# Pipeline de données transport — Île-de-France

Projet de **data engineering** qui collecte des horaires de transport en temps réel via l'API PRIM (Île-de-France Mobilités), les stocke, les transforme dans PostgreSQL et les visualise dans un dashboard Streamlit.

## Objectif

Construire un pipeline batch complet :

- **Ingestion** : récupération des données via API
- **Data Lake** : archivage brut en JSON
- **ETL** : extraction et nettoyage avec Pandas
- **Data Warehouse** : stockage PostgreSQL (`raw` + `clean`)
- **Visualisation** : dashboard métier (retards, heures de pointe)

## Architecture

```
API PRIM (IDFM)
      │
      ▼
  main.py ──────────────────► data/raw/response.json
      │
      ▼
load_to_postgres.py ──────► PostgreSQL : raw_transport
      │
      ▼
clean_to_postgres.py ─────► PostgreSQL : clean_transport
      │
      ▼
dashboard/app.py ─────────► Dashboard Streamlit
```

## Stack technique

| Couche | Outils |
|--------|--------|
| Ingestion | Python, `requests` |
| Data Lake | Fichiers JSON locaux |
| Transformation | Pandas |
| Base de données | PostgreSQL, SQLAlchemy |
| Visualisation | Streamlit |

## Structure du projet

```
transport-data-pipeline/
├── ingestion/
│   ├── main.py                 # Appel API + sauvegarde JSON
│   ├── load_to_postgres.py     # JSON → raw_transport
│   └── clean_to_postgres.py    # raw_transport → clean_transport
├── dashboard/
│   └── app.py                  # Dashboard Streamlit
├── data/
│   └── raw/                    # Données brutes (JSON généré localement)
├── requirements.txt
└── README.md
```

## Prérequis

- Python 3.10+
- PostgreSQL installé localement
- Une clé API PRIM ([portail Île-de-France Mobilités](https://prim.iledefrance-mobilites.fr/))

## Installation

```bash
# Cloner le repo
git clone https://github.com/TON_USERNAME/transport-data-pipeline.git
cd transport-data-pipeline

# Environnement virtuel
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux / macOS

# Dépendances
pip install -r requirements.txt
```

### Base PostgreSQL

Créer une base nommée `transport_db` :

```sql
CREATE DATABASE transport_db;
```

Par défaut, les scripts utilisent :

```
postgresql://postgres:root@localhost:5432/transport_db
```

Adapte l'URL si ton utilisateur ou mot de passe est différent.

### Clé API

> **Important :** ne commite jamais ta clé API sur GitHub.

Avant de pousser le projet, remplace la clé en dur dans `main.py` par une variable d'environnement (recommandé).

## Lancer le pipeline

Exécuter les scripts **dans cet ordre**, depuis la racine du projet :

### 1. Ingestion (API → JSON)

```bash
python ingestion/main.py
```

Résultat : `data/raw/response.json` + status HTTP `200`.

### 2. Chargement brut (JSON → PostgreSQL)

```bash
python ingestion/load_to_postgres.py
```

Résultat : table `raw_transport` créée dans PostgreSQL.

### 3. Transformation (nettoyage)

```bash
python ingestion/clean_to_postgres.py
```

Résultat : table `clean_transport` créée dans PostgreSQL.

### 4. Dashboard

```bash
streamlit run dashboard/app.py
```

Ouvrir : [http://localhost:8501](http://localhost:8501)

## Modèle de données

### `raw_transport` (données brutes)

| Colonne | Description |
|---------|-------------|
| `line_name` | Numéro de ligne (ex. 124, M4) |
| `direction` | Sens du trajet (Aller / Retour) |
| `stop_ref` | Identifiant de l'arrêt |
| `expected_departure` | Heure de passage estimée |
| `status` | Statut (`ON_TIME`, `DELAYED`, etc.) |

### `clean_transport` (données nettoyées)

Colonnes de `raw_transport` + :

| Colonne | Description |
|---------|-------------|
| `departure_hour` | Heure extraite (0–23) |
| `departure_minute` | Minute extraite |
| `departure_second` | Seconde extraite |
| `is_delayed` | `True` si retard, sinon `False` |

Transformations appliquées :

- Suppression des lignes sans arrêt ou sans horaire
- Suppression des doublons
- Conversion des dates en `datetime`
- Création d'indicateurs métier (retard, heure)

## Métriques du dashboard

- Nombre total de passages
- Nombre de retards
- Taux de ponctualité
- Retards par ligne
- Passages par heure (heures de pointe)

## Source de données

- **API** : [PRIM — Estimated Timetable](https://prim.iledefrance-mobilites.fr/)
- **Format** : SIRI Lite (JSON)
- **Authentification** : header `apikey`

## Améliorations possibles

- [ ] Variables d'environnement (`.env`) pour la clé API et PostgreSQL
- [ ] Orchestration avec Apache Airflow
- [ ] Conteneurisation Docker
- [ ] Pipeline automatisé (cron / scheduler)
- [ ] Tests unitaires
- [ ] Déploiement cloud (AWS S3, BigQuery, etc.)

## Auteur

Projet réalisé dans le cadre d'un apprentissage en **data engineering**.

## Licence

Données : [ODbL](https://opendatacommons.org/licenses/odbl/) — API Île-de-France Mobilités.
