# FlowDesk — Plateforme d'automatisation et de pilotage des demandes

**FlowDesk** est une plateforme de **transformation digitale** qui automatise le
traitement des demandes entrantes et les pilote depuis un **tableau de bord** en
temps réel.

> **Capter → Automatiser → Piloter.**
> Une demande arrive (formulaire web, **n8n**, import CSV) → un **moteur
> d'automatisation** la catégorise, la priorise et l'assigne au bon service →
> tout est suivi sur un **tableau de bord** avec indicateurs et graphiques.

Ce projet réunit en un seul produit : **automatisation no-code (n8n)**, **développement
web**, **API REST**, **base de données** et **data / tableau de bord**.

![Architecture de FlowDesk](docs/architecture.png)

---

## Pourquoi ce projet

Dans beaucoup d'organisations, les demandes (support, commercial, RH…) arrivent
par plusieurs canaux et sont triées **à la main**, ce qui est lent et source
d'erreurs. FlowDesk montre comment **automatiser ce tri** et **piloter l'activité**
par la donnée — exactement la logique d'un projet de transformation digitale.

## Fonctionnalités

- **Capture multi-canal** : formulaire web, **webhook n8n**, import **CSV**
- **Moteur d'automatisation** qui, pour chaque demande, **sans intervention humaine** :
  - **catégorise** (Support, Commercial, RH, Partenariat…) selon des mots-clés,
  - **calcule un score de priorité** (Basse → Urgente) à partir de plusieurs signaux,
  - **assigne** automatiquement au bon service,
  - **génère une notification** (e-mail / Slack pour les urgences).
- **Tableau de bord** : KPI (total, urgentes, taux d'automatisation, taux de
  traitement) + **graphiques** (par statut, catégorie, priorité) + tableau de gestion
- **Flux d'activité** affichant les notifications générées automatiquement
- **API REST** complète + tests automatisés

## Le moteur d'automatisation en bref

| Étape | Ce qui se passe | Exemple |
|-------|-----------------|---------|
| Catégorisation | mots-clés → catégorie | « panne », « erreur » → **Support technique** |
| Priorisation | score (0–100) → niveau | « urgent », « critique » → **Urgente** |
| Assignation | catégorie → service | Support technique → **Équipe Support** |
| Notification | message au responsable | Slack si urgent, e-mail sinon |

Toutes ces règles sont **explicites et modifiables** (dans `flowdesk/automation.py`).

---

## Technologies

Python · Flask · Flask-SQLAlchemy (ORM) · SQLite · pandas (import CSV) ·
JavaScript · Chart.js · **n8n** (automatisation no-code) · pytest

## Installation et lancement

```bash
pip install -r requirements.txt
python seed_data.py     # remplit la base avec des demandes d'exemple
python run.py           # démarre le serveur
```

Puis ouvrir **http://127.0.0.1:5000** :
- `/` — le tableau de bord
- `/soumettre` — le formulaire de demande (montre l'automatisation en direct)

## L'API REST

| Méthode | Route | Rôle |
|---------|-------|------|
| POST | `/api/demandes` | Créer une demande (déclenche l'automatisation) |
| GET | `/api/demandes` | Lister (filtres : statut, catégorie, priorité) |
| PUT | `/api/demandes/<id>` | Mettre à jour (statut, responsable…) |
| DELETE | `/api/demandes/<id>` | Supprimer |
| GET | `/api/stats` | Indicateurs du tableau de bord |
| GET | `/api/notifications` | Dernières notifications générées |
| POST | `/api/webhook/n8n` | Point d'entrée pour un scénario n8n |
| POST | `/api/import` | Import en masse depuis un CSV |

## Intégration n8n (no-code)

Le dossier [`n8n/`](n8n/) contient un **workflow importable** (`workflow_intake.json`)
et son explication : il capte une demande externe, met en forme les champs et
l'envoie à l'API FlowDesk, puis alerte l'équipe si la demande est urgente.

## Structure du projet

```
flowdesk/
├── flowdesk/
│   ├── __init__.py      # fabrique de l'application (create_app)
│   ├── database.py      # base de données (SQLAlchemy)
│   ├── models.py        # modèles Demande + Notification
│   ├── automation.py    # ⭐ moteur d'automatisation (règles)
│   └── api.py           # API REST (CRUD, webhook, import, stats)
├── templates/           # tableau de bord + formulaire
├── static/              # CSS + JavaScript (Chart.js)
├── n8n/                 # workflow no-code importable + doc
├── tests/               # tests (moteur + API)
├── docs/architecture.png
├── seed_data.py · run.py · requirements.txt
```

## Tests

```bash
pytest
```

---

## Auteure

Projet réalisé par **Safoura Mamboune Ndam** — étudiante en ingénierie informatique,
spécialité **Transformation Digitale & Innovation**.
