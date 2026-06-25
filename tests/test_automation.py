"""
Tests du moteur d'automatisation (categorisation, priorisation, assignation).

On utilise un petit objet "factice" pour representer une demande, sans avoir
besoin de la base de donnees.
"""

from types import SimpleNamespace

from flowdesk.automation import (
    categoriser, calculer_score, score_vers_priorite, traiter_demande,
)


def test_categorisation_support():
    assert categoriser("Le site est en panne, grosse erreur") == "Support technique"


def test_categorisation_commercial():
    assert categoriser("Je voudrais un devis pour un abonnement") == "Commercial"


def test_categorisation_rh():
    assert categoriser("Candidature pour une alternance") == "RH / Recrutement"


def test_categorisation_defaut():
    assert categoriser("Bonjour, simple question") == "Autre"


def test_score_augmente_avec_urgence():
    base = calculer_score("probleme", "Formulaire web", "Autre")
    urgent = calculer_score("probleme urgent et critique", "Formulaire web", "Autre")
    assert urgent > base


def test_score_vers_priorite():
    assert score_vers_priorite(90) == "Urgente"
    assert score_vers_priorite(60) == "Haute"
    assert score_vers_priorite(35) == "Moyenne"
    assert score_vers_priorite(10) == "Basse"


def test_traiter_demande_complete():
    demande = SimpleNamespace(
        titre="Panne totale urgente", description="Le service est critique et bloquant",
        canal="n8n",
    )
    notif = traiter_demande(demande)
    # La demande doit etre categorisee, priorisee, assignee
    assert demande.categorie == "Support technique"
    assert demande.priorite == "Urgente"
    assert demande.responsable == "Equipe Support"
    assert demande.traitee_auto is True
    # Une notification est generee, vers le bon destinataire
    assert notif["destinataire"] == "Equipe Support"
    assert notif["canal"] == "Slack"  # urgent -> Slack
