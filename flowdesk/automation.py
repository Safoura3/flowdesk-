"""
Moteur d'automatisation de FlowDesk.

C'est le coeur "intelligent" de la plateforme. Quand une demande arrive, ce
module la traite AUTOMATIQUEMENT, comme le ferait un scenario no-code (n8n) :

  1. Categorisation   : devine la categorie a partir de mots-cles.
  2. Priorisation     : calcule un score puis une priorite (Basse -> Urgente).
  3. Assignation      : attribue un responsable selon la categorie.
  4. Notification     : redige une notification a envoyer au responsable.

Tout est base sur des regles claires et modifiables (pas de boite noire), ce
qui correspond a une logique d'automatisation metier.
"""

# --- 1. Regles de categorisation : categorie -> mots-cles declencheurs ---
REGLES_CATEGORIE = {
    "Support technique": ["bug", "panne", "erreur", "ne fonctionne", "plante",
                           "casse", "probleme technique", "connexion", "acces"],
    "Commercial": ["devis", "prix", "tarif", "acheter", "commande", "abonnement",
                   "facture", "offre", "achat"],
    "RH / Recrutement": ["candidature", "cv", "stage", "alternance", "emploi",
                          "poste", "recrutement", "entretien"],
    "Partenariat": ["partenariat", "collaboration", "partenaire", "sponsor"],
}

# --- 2. Mots-cles qui augmentent l'urgence (avec leur poids) ---
MOTS_URGENCE = {
    "urgent": 40, "urgente": 40, "immediat": 35, "bloquant": 35, "critique": 40,
    "panne totale": 50, "ne fonctionne plus": 30, "tres important": 20, "rapidement": 15,
}

# --- 3. Assignation : categorie -> responsable / equipe ---
ASSIGNATION = {
    "Support technique": "Equipe Support",
    "Commercial": "Equipe Commerciale",
    "RH / Recrutement": "Service RH",
    "Partenariat": "Direction",
    "Autre": "Accueil general",
}

# --- Poids selon le canal d'arrivee ---
POIDS_CANAL = {"n8n": 10, "API": 10, "Email": 5, "Formulaire web": 0, "Import CSV": 0}


def categoriser(texte: str) -> str:
    """Renvoie la categorie de la demande a partir de son texte."""
    texte = texte.lower()
    for categorie, mots in REGLES_CATEGORIE.items():
        if any(mot in texte for mot in mots):
            return categorie
    return "Autre"


def calculer_score(texte: str, canal: str, categorie: str) -> int:
    """Calcule un score de priorite (0 a 100) a partir de plusieurs signaux."""
    texte = texte.lower()
    score = 20  # score de base

    # Mots d'urgence
    for mot, poids in MOTS_URGENCE.items():
        if mot in texte:
            score += poids

    # Le support technique est prioritaire par nature
    if categorie == "Support technique":
        score += 15
    if categorie == "Commercial":
        score += 10

    # Canal
    score += POIDS_CANAL.get(canal, 0)

    return max(0, min(100, score))


def score_vers_priorite(score: int) -> str:
    """Convertit un score numerique en niveau de priorite lisible."""
    if score >= 80:
        return "Urgente"
    if score >= 55:
        return "Haute"
    if score >= 30:
        return "Moyenne"
    return "Basse"


def traiter_demande(demande) -> dict:
    """Applique toute la chaine d'automatisation a une demande.

    Modifie directement l'objet `demande` (categorie, priorite, score,
    responsable, statut) et renvoie un dictionnaire decrivant la notification
    a generer.
    """
    texte = f"{demande.titre} {demande.description}"

    # 1. Categorisation
    demande.categorie = categoriser(texte)

    # 2. Priorisation
    demande.score = calculer_score(texte, demande.canal, demande.categorie)
    demande.priorite = score_vers_priorite(demande.score)

    # 3. Assignation
    demande.responsable = ASSIGNATION.get(demande.categorie, "Accueil general")

    # 4. Statut : les demandes urgentes restent "Nouvelle" (a traiter vite),
    #    les autres sont marquees comme prises en charge automatiquement.
    demande.statut = "Nouvelle" if demande.priorite == "Urgente" else "En cours"
    demande.traitee_auto = True

    # 5. Notification a envoyer au responsable
    message = (
        f"Nouvelle demande #{getattr(demande, 'id', '?')} : \"{demande.titre}\". "
        f"Categorie : {demande.categorie}. Priorite : {demande.priorite} "
        f"(score {demande.score}). Assignee a {demande.responsable}."
    )
    return {
        "canal": "Email" if demande.priorite != "Urgente" else "Slack",
        "destinataire": demande.responsable,
        "message": message,
    }
