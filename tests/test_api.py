"""
Tests de l'API REST de FlowDesk (base SQLite en memoire).
"""

import pytest

from flowdesk import create_app
from flowdesk.database import db


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        db.create_all()
    with app.test_client() as client:
        yield client


def test_creation_declenche_automatisation(client):
    r = client.post("/api/demandes", json={"titre": "Panne urgente", "description": "erreur critique bloquante"})
    assert r.status_code == 201
    d = r.get_json()
    # Le moteur a renseigne automatiquement ces champs
    assert d["categorie"] == "Support technique"
    assert d["priorite"] == "Urgente"
    assert d["responsable"] == "Equipe Support"
    assert d["traitee_auto"] is True


def test_titre_obligatoire(client):
    assert client.post("/api/demandes", json={"description": "sans titre"}).status_code == 400


def test_webhook_n8n(client):
    r = client.post("/api/webhook/n8n", json={"titre": "Devis abonnement", "description": "prix annuel"})
    assert r.status_code == 201
    d = r.get_json()["demande"]
    assert d["canal"] == "n8n"
    assert d["categorie"] == "Commercial"


def test_liste_et_filtre(client):
    client.post("/api/demandes", json={"titre": "Panne", "description": "erreur"})
    client.post("/api/demandes", json={"titre": "Devis", "description": "tarif"})
    toutes = client.get("/api/demandes").get_json()
    assert len(toutes) == 2
    support = client.get("/api/demandes?categorie=Support technique").get_json()
    assert len(support) == 1


def test_maj_statut(client):
    d = client.post("/api/demandes", json={"titre": "Test"}).get_json()
    r = client.put(f"/api/demandes/{d['id']}", json={"statut": "Traitee"})
    assert r.get_json()["statut"] == "Traitee"


def test_stats(client):
    client.post("/api/demandes", json={"titre": "Panne urgente critique"})
    client.post("/api/demandes", json={"titre": "Question simple"})
    s = client.get("/api/stats").get_json()
    assert s["total"] == 2
    assert s["taux_automatisation"] == 100
    assert "par_categorie" in s


def test_notifications_generees(client):
    client.post("/api/demandes", json={"titre": "Panne"})
    notifs = client.get("/api/notifications").get_json()
    assert len(notifs) == 1
