from .models import DemandeDevis


Produit = DemandeDevis.Produit
CATALOGUE = {
    "etiquette-ronde": (Produit.ETIQUETTES, "Logo rond en rouleau"),
    "etiquette-rectangle": (Produit.ETIQUETTES, "Bandeau rectangulaire en rouleau"),
    "feuille-ronde": (Produit.ETIQUETTES, "Feuille 8\u00bd \u00d7 11 po, autocollants ronds"),
    "feuille-rectangle": (Produit.ETIQUETTES, "Feuille 8\u00bd \u00d7 11 po, autocollants rectangulaires"),
    "atelier-inspection": (Produit.ETIQUETTES, "\u00c9tiquette perfor\u00e9e Inspection"),
    "atelier-reparation": (Produit.ETIQUETTES, "\u00c9tiquette perfor\u00e9e \u00c0 r\u00e9parer"),
    "atelier-monogramme": (Produit.ETIQUETTES, "\u00c9tiquette perfor\u00e9e Monogramme"),
    "carte-classique": (Produit.CARTES, "Carte classique"),
    "carte-contraste": (Produit.CARTES, "Carte contrast\u00e9e"),
    "carte-merci-commerce": (Produit.REMERCIEMENT, "Carte Merci pour votre achat"),
    "depliant-double": (Produit.DEPLIANTS, "D\u00e9pliant deux volets"),
    "depliant-triple": (Produit.DEPLIANTS, "D\u00e9pliant trois volets"),
    "mariage-faire-part": (Produit.MARIAGE, "Faire-part de mariage"),
    "mariage-reponse": (Produit.MARIAGE, "Carte de r\u00e9ponse (RSVP)"),
    "mariage-merci": (Produit.MARIAGE, "Carte de remerciement"),
    "mariage-menu": (Produit.MARIAGE, "Menu de table"),
    "mariage-marque-place": (Produit.MARIAGE, "Marque-place"),
    "chandail-imprime": (Produit.CHANDAILS, "Chandail avec logo ou texte"),
    "bougie-etiquette": (Produit.BOUGIES, "Bougie en pot avec \u00e9tiquette personnalis\u00e9e"),
    "sac-toile": (Produit.SACS, "Sac en toile avec logo ou texte"),
    "affiche": (Produit.AFFICHES, "Affiche personnalis\u00e9e"),
    "sur-mesure": (Produit.SUR_MESURE, "Projet sur mesure"),
    "couleur-epreuve": (Produit.ECHANTILLONS, "\u00c9preuve couleur pour premier tirage"),
    "couleur-peinture": (Produit.ECHANTILLONS, "\u00c9chantillons de peinture"),
    "couleur-conseil": (Produit.ECHANTILLONS, "Conseil pour choisir une peinture"),
}

ENSEMBLE_PETIT_COMMERCE = {
    "carte-classique": 50,
    "feuille-ronde": 10,
    "carte-merci-commerce": 50,
}

COLLECTIONS = (
    (
        "echantillons-couleur", "Biblioth\u00e8que de couleurs et \u00e9chantillons",
        "img/boutique-echantillons.jpg",
        "\u00c9preuve imprim\u00e9e et plaquettes d'essai de peinture.",
        "Pour un premier tirage ou une pi\u00e8ce \u00e0 repeindre : choisissez une \u00e9preuve, des \u00e9chantillons ou un conseil.",
        ("couleur-epreuve", "couleur-peinture", "couleur-conseil"),
    ),
    (
        "feuilles", "\u00c9tiquettes en feuilles 8\u00bd \u00d7 11 po", "img/boutique-feuilles.jpg",
        "Deux feuilles format lettre d'autocollants ronds et rectangulaires.",
        "Autocollants avec votre logo, livr\u00e9s en feuilles format lettre. Quantit\u00e9 par feuille \u00e0 confirmer selon la taille des \u00e9tiquettes.",
        ("feuille-ronde", "feuille-rectangle"),
    ),
    (
        "cadeaux", "Chandails, bougies et sacs", "img/boutique-cadeaux.jpg",
        "Chandail, bougie en pot et sac en toile avec motifs assortis.",
        "Ajoutez votre logo ou votre texte. Pr\u00e9cisez les tailles, couleurs ou d\u00e9tails souhait\u00e9s dans votre demande.",
        ("chandail-imprime", "bougie-etiquette", "sac-toile"),
    ),
    (
        "mariage", "Papeterie de mariage", "img/boutique-mariage.jpg",
        "Faire-part, carte de r\u00e9ponse, carte de remerciement, menu et marque-place assortis.",
        "Une collection assortie, personnalis\u00e9e avec vos pr\u00e9noms, vos couleurs et votre texte.",
        ("mariage-faire-part", "mariage-reponse", "mariage-merci", "mariage-menu",
         "mariage-marque-place"),
    ),
    (
        "rouleaux", "\u00c9tiquettes en rouleau", "img/boutique-rouleaux.jpg",
        "Deux rouleaux d'autocollants noirs et blancs, ronds et rectangulaires.",
        "Pour vos pots, emballages ou sacs, avec votre logo.",
        ("etiquette-ronde", "etiquette-rectangle"),
    ),
    (
        "atelier", "\u00c9tiquettes d'atelier", "img/boutique-atelier.jpg",
        "Trois maquettes d'\u00e9tiquettes perfor\u00e9es en noir et blanc.",
        "Pour identifier vos pi\u00e8ces, suivre un lot ou noter une r\u00e9paration.",
        ("atelier-inspection", "atelier-reparation", "atelier-monogramme"),
    ),
    (
        "cartes-depliants", "Cartes d'affaires et d\u00e9pliants", "img/boutique-papeterie.jpg",
        "Deux cartes d'affaires et deux d\u00e9pliants assortis.",
        "Pour laisser vos coordonn\u00e9es ou pr\u00e9senter vos services.",
        ("carte-classique", "carte-contraste", "depliant-double", "depliant-triple"),
    ),
    (
        "autres", "Autres projets d'impression", "", "",
        "Une affiche, un prospectus ou un format que vous ne voyez pas ici?",
        ("affiche", "sur-mesure"),
    ),
)


def collections():
    return [
        {
            "code": code, "titre": titre, "image": image, "alt": alt,
            "description": description, "modeles": [ligne_panier(modele, 1) for modele in modeles],
        }
        for code, titre, image, alt, description, modeles in COLLECTIONS
    ]


def ligne_panier(code, quantite):
    produit, modele = CATALOGUE[code]
    return {
        "code": code, "produit": produit, "modele": modele, "quantite": quantite,
        "unite": "feuilles" if code.startswith("feuille-") else "",
    }
