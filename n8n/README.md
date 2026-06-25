# Automatisation no-code avec n8n

Ce dossier contient un **workflow n8n** réel et importable qui alimente FlowDesk.
n8n est un outil d'automatisation **no-code** : on relie des « blocs » (nœuds) pour
créer un scénario, sans écrire de code.

## Le scénario : `workflow_intake.json`

```
[Webhook]  →  [Mise en forme]  →  [Envoyer à FlowDesk]  →  [Priorité urgente ?] ─┬─► [Alerter l'équipe]
 demande        des champs          (POST API)                                    └─► [File standard]
 entrante
```

Étape par étape :

1. **Webhook (demande entrante)** — point d'entrée. n8n reçoit une demande
   depuis une source externe (formulaire d'un site, e-mail, autre application…).
2. **Mise en forme des champs** — harmonise les noms de champs
   (`sujet`/`message`/`nom` → `titre`/`description`/`demandeur`).
3. **Envoyer à FlowDesk** — envoie la demande à l'API FlowDesk
   (`POST http://localhost:5000/api/webhook/n8n`). C'est FlowDesk qui applique
   ensuite la catégorisation, la priorisation et l'assignation.
4. **Priorité urgente ?** — teste la priorité renvoyée par FlowDesk.
5. **Alerter l'équipe** — si la demande est urgente, on déclenche une alerte
   (Slack, e-mail…). Sinon, elle part dans la file standard.

> Les deux derniers nœuds sont des emplacements (« No Op ») prêts à être
> remplacés par un vrai nœud Slack ou Gmail selon vos besoins.

## Comment l'importer dans n8n

1. Installer / ouvrir n8n (https://n8n.io — version cloud ou auto-hébergée).
2. Menu **« Import from File »** → choisir `workflow_intake.json`.
3. Démarrer FlowDesk en local (`python run.py`).
4. Activer le workflow, puis envoyer une requête de test sur l'URL du webhook :

```bash
curl -X POST http://localhost:5678/webhook/flowdesk-demande \
     -H "Content-Type: application/json" \
     -d '{"sujet":"Panne urgente du site","message":"Le site ne repond plus","nom":"Client Test","email":"test@exemple.com"}'
```

La demande apparaît alors dans le tableau de bord FlowDesk, déjà catégorisée et priorisée.

> Selon la version de n8n, un nœud peut demander d'être resélectionné après import :
> c'est normal, la logique du scénario reste identique.
