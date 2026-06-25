"""
Remplit la base avec des demandes d'exemple realistes.

Chaque demande passe par le VRAI moteur d'automatisation : sa categorie, sa
priorite, son score et son responsable sont donc calcules automatiquement,
exactement comme en conditions reelles.
"""
from flowdesk import create_app
from flowdesk.database import db
from flowdesk.models import Demande, Notification
from flowdesk.automation import traiter_demande

app = create_app()

# (titre, description, canal, demandeur)
EXEMPLES = [
    ("Le site est en panne totale", "Impossible de se connecter, erreur critique cote client.", "Email", "Client Alpha"),
    ("Demande de devis pour 50 licences", "Nous souhaitons un tarif pour un abonnement annuel.", "Formulaire web", "Societe Beta"),
    ("Candidature alternance developpeur", "Je postule pour une alternance, CV en piece jointe.", "Formulaire web", "Etudiant Gamma"),
    ("Bug sur la page de paiement", "La page plante quand je valide ma commande.", "n8n", "Client Delta"),
    ("Proposition de partenariat", "Nous aimerions discuter d'une collaboration.", "Email", "Partenaire Epsilon"),
    ("Probleme de connexion urgent", "Acces bloquant pour toute l'equipe, tres important.", "n8n", "Client Zeta"),
    ("Question sur la facture du mois", "Je ne comprends pas un montant sur ma facture.", "Formulaire web", "Client Eta"),
    ("Demande d'information generale", "Quels sont vos horaires d'ouverture ?", "Formulaire web", "Visiteur Theta"),
    ("Erreur lors de l'export des donnees", "L'export Excel ne fonctionne plus depuis hier.", "Email", "Client Iota"),
    ("Recrutement stage marketing", "Recherche un stage en marketing digital.", "Import CSV", "Etudiant Kappa"),
    ("Commande de materiel", "Je souhaite acheter 10 unites du produit X.", "API", "Client Lambda"),
    ("Panne critique serveur", "Panne totale, service indisponible, urgent.", "n8n", "Client Mu"),
]

with app.app_context():
    db.drop_all()
    db.create_all()
    for titre, desc, canal, demandeur in EXEMPLES:
        d = Demande(titre=titre, description=desc, canal=canal, demandeur=demandeur,
                    email=demandeur.lower().replace(" ", ".") + "@exemple.com")
        notif = traiter_demande(d)
        db.session.add(d)
        db.session.flush()
        db.session.add(Notification(demande_id=d.id, canal=notif["canal"],
                                    destinataire=notif["destinataire"], message=notif["message"]))
    db.session.commit()
    print(f"{len(EXEMPLES)} demandes d'exemple creees et traitees automatiquement.")
