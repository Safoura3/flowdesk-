"""
Modeles de donnees de FlowDesk.

Deux tables :
- Demande : une demande entrante (formulaire, n8n, import CSV...).
- Notification : trace des notifications generees automatiquement par le moteur.
"""

from datetime import datetime, timezone

from .database import db


# Valeurs de reference (utilisees pour la validation et le tableau de bord)
STATUTS = ["Nouvelle", "En cours", "Traitee"]
PRIORITES = ["Basse", "Moyenne", "Haute", "Urgente"]
CANAUX = ["Formulaire web", "n8n", "Import CSV", "Email", "API"]


def _maintenant() -> datetime:
    """Date/heure actuelle (UTC), compatible avec les versions futures de Python."""
    return datetime.now(timezone.utc)


class Demande(db.Model):
    """Une demande entrante a traiter."""

    __tablename__ = "demandes"

    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    canal = db.Column(db.String(40), nullable=False, default="Formulaire web")
    demandeur = db.Column(db.String(120), nullable=False, default="")
    email = db.Column(db.String(160), nullable=False, default="")

    # Champs renseignes automatiquement par le moteur d'automatisation
    categorie = db.Column(db.String(60), nullable=False, default="Autre")
    priorite = db.Column(db.String(20), nullable=False, default="Moyenne")
    score = db.Column(db.Integer, nullable=False, default=0)
    responsable = db.Column(db.String(80), nullable=False, default="Non assigne")
    statut = db.Column(db.String(20), nullable=False, default="Nouvelle")
    traitee_auto = db.Column(db.Boolean, nullable=False, default=False)

    date_creation = db.Column(db.DateTime, nullable=False, default=_maintenant)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "titre": self.titre,
            "description": self.description,
            "canal": self.canal,
            "demandeur": self.demandeur,
            "email": self.email,
            "categorie": self.categorie,
            "priorite": self.priorite,
            "score": self.score,
            "responsable": self.responsable,
            "statut": self.statut,
            "traitee_auto": self.traitee_auto,
            "date_creation": self.date_creation.isoformat(),
        }


class Notification(db.Model):
    """Notification generee automatiquement lors du traitement d'une demande."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    demande_id = db.Column(db.Integer, db.ForeignKey("demandes.id"), nullable=False)
    canal = db.Column(db.String(40), nullable=False, default="Email")  # ou Slack, etc.
    destinataire = db.Column(db.String(80), nullable=False, default="")
    message = db.Column(db.Text, nullable=False, default="")
    date_creation = db.Column(db.DateTime, nullable=False, default=_maintenant)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "demande_id": self.demande_id,
            "canal": self.canal,
            "destinataire": self.destinataire,
            "message": self.message,
            "date_creation": self.date_creation.isoformat(),
        }
