"""
API REST de FlowDesk.

Routes principales (toutes en JSON) :
    POST   /api/demandes          -> creer une demande (declenche l'automatisation)
    GET    /api/demandes          -> lister (filtres : statut, categorie, priorite)
    GET    /api/demandes/<id>     -> detail
    PUT    /api/demandes/<id>     -> mettre a jour (statut, responsable...)
    DELETE /api/demandes/<id>     -> supprimer
    GET    /api/stats             -> indicateurs du tableau de bord
    GET    /api/notifications     -> dernieres notifications generees
    POST   /api/webhook/n8n       -> point d'entree pour un scenario n8n
    POST   /api/import            -> import en masse depuis un fichier CSV
"""

import io

import pandas as pd
from flask import Blueprint, request, jsonify, abort

from .database import db
from .models import Demande, Notification, STATUTS, PRIORITES
from .automation import traiter_demande

api = Blueprint("api", __name__)


def _creer_demande(donnees: dict, canal_force: str | None = None) -> Demande:
    """Cree une demande, lui applique l'automatisation et genere la notification.

    C'est la fonction centrale, reutilisee par le formulaire web, le webhook n8n
    et l'import CSV.
    """
    if not donnees.get("titre"):
        raise ValueError("Le champ 'titre' est obligatoire.")

    demande = Demande(
        titre=str(donnees["titre"]).strip(),
        description=str(donnees.get("description", "")).strip(),
        canal=canal_force or donnees.get("canal", "Formulaire web"),
        demandeur=str(donnees.get("demandeur", "")).strip(),
        email=str(donnees.get("email", "")).strip(),
    )

    # --- Automatisation ---
    notif = traiter_demande(demande)

    db.session.add(demande)
    db.session.flush()  # pour obtenir l'id de la demande

    db.session.add(Notification(
        demande_id=demande.id,
        canal=notif["canal"],
        destinataire=notif["destinataire"],
        message=notif["message"],
    ))
    db.session.commit()
    return demande


@api.post("/demandes")
def creer_demande():
    donnees = request.get_json(silent=True) or request.form.to_dict()
    try:
        demande = _creer_demande(donnees)
    except ValueError as e:
        abort(400, description=str(e))
    return jsonify(demande.to_dict()), 201


@api.get("/demandes")
def lister_demandes():
    requete = Demande.query
    for champ in ("statut", "categorie", "priorite"):
        valeur = request.args.get(champ)
        if valeur:
            requete = requete.filter(getattr(Demande, champ) == valeur)
    demandes = requete.order_by(Demande.score.desc(), Demande.date_creation.desc()).all()
    return jsonify([d.to_dict() for d in demandes])


@api.get("/demandes/<int:demande_id>")
def detail_demande(demande_id: int):
    demande = db.session.get(Demande, demande_id)
    if demande is None:
        abort(404, description="Demande introuvable.")
    return jsonify(demande.to_dict())


@api.put("/demandes/<int:demande_id>")
def modifier_demande(demande_id: int):
    demande = db.session.get(Demande, demande_id)
    if demande is None:
        abort(404, description="Demande introuvable.")
    donnees = request.get_json(silent=True) or {}
    if donnees.get("statut") in STATUTS:
        demande.statut = donnees["statut"]
    if donnees.get("priorite") in PRIORITES:
        demande.priorite = donnees["priorite"]
    if "responsable" in donnees:
        demande.responsable = str(donnees["responsable"]).strip()
    db.session.commit()
    return jsonify(demande.to_dict())


@api.delete("/demandes/<int:demande_id>")
def supprimer_demande(demande_id: int):
    demande = db.session.get(Demande, demande_id)
    if demande is None:
        abort(404, description="Demande introuvable.")
    db.session.delete(demande)
    db.session.commit()
    return jsonify({"message": "Demande supprimee", "id": demande_id})


@api.get("/notifications")
def lister_notifications():
    notifs = Notification.query.order_by(Notification.date_creation.desc()).limit(20).all()
    return jsonify([n.to_dict() for n in notifs])


@api.post("/webhook/n8n")
def webhook_n8n():
    """Point d'entree appele par un scenario n8n (canal force a 'n8n')."""
    donnees = request.get_json(silent=True) or {}
    try:
        demande = _creer_demande(donnees, canal_force="n8n")
    except ValueError as e:
        abort(400, description=str(e))
    return jsonify({"ok": True, "demande": demande.to_dict()}), 201


@api.post("/import")
def importer_csv():
    """Importe plusieurs demandes depuis un fichier CSV (colonnes : titre, description...)."""
    fichier = request.files.get("fichier")
    if not fichier:
        abort(400, description="Aucun fichier fourni.")
    try:
        contenu = fichier.read().decode("utf-8")
        df = pd.read_csv(io.StringIO(contenu))
    except Exception as e:  # noqa: BLE001
        abort(400, description=f"Fichier CSV invalide : {e}")

    cree = 0
    for _, ligne in df.iterrows():
        donnees = {k: ("" if pd.isna(v) else v) for k, v in ligne.items()}
        try:
            _creer_demande(donnees, canal_force="Import CSV")
            cree += 1
        except ValueError:
            continue
    return jsonify({"importees": cree})


@api.get("/stats")
def statistiques():
    """Calcule les indicateurs affiches sur le tableau de bord."""
    demandes = Demande.query.all()
    total = len(demandes)

    par_statut = {s: 0 for s in STATUTS}
    par_priorite = {p: 0 for p in PRIORITES}
    par_categorie: dict[str, int] = {}

    for d in demandes:
        par_statut[d.statut] = par_statut.get(d.statut, 0) + 1
        par_priorite[d.priorite] = par_priorite.get(d.priorite, 0) + 1
        par_categorie[d.categorie] = par_categorie.get(d.categorie, 0) + 1

    traitees = par_statut.get("Traitee", 0)
    auto = sum(1 for d in demandes if d.traitee_auto)
    urgentes = sum(1 for d in demandes if d.priorite == "Urgente" and d.statut != "Traitee")

    return jsonify({
        "total": total,
        "traitees": traitees,
        "urgentes": urgentes,
        "taux_automatisation": round(100 * auto / total) if total else 0,
        "taux_traitement": round(100 * traitees / total) if total else 0,
        "par_statut": par_statut,
        "par_priorite": par_priorite,
        "par_categorie": par_categorie,
    })
