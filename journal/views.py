from uuid import uuid4

from django import forms
from django.contrib import messages
from django.conf import settings
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .boutique import CATALOGUE, ENSEMBLE_PETIT_COMMERCE, collections, ligne_panier
from .nuancier import FAMILLES, rechercher_teintes
from .forms import (
    AbonneForm,
    CommentaireForm,
    DemandeDevisForm,
    DemandePubliciteForm,
    DevisPanierForm,
    QuestionDuJourForm,
)
from .models import (
    Article,
    Categorie,
    DemandeDevis,
    DemandePublicite,
    EchantillonCouleur,
    EnBref,
    InfoDuJour,
    NumeroMagazine,
    QuestionDuJour,
    ReponseQuestionDuJour,
)


def _articles_publies():
    return Article.objects.filter(publie=True).select_related("categorie")


def _question_du_jour():
    return QuestionDuJour.objects.filter(
        active=True,
        date_affichage__lte=timezone.localdate(),
    ).first()


def _nouvelles_en_bref():
    return EnBref.objects.filter(
        publie=True,
        date_publication__lte=timezone.now(),
    )[:6]


def _article_layout(article_obj):
    photos = list(article_obj.photos.all())
    photos_by_marker = {}
    gallery_photos = []
    for photo in photos:
        if photo.apres_paragraphe:
            photos_by_marker.setdefault(photo.apres_paragraphe, []).append(photo)
        else:
            gallery_photos.append(photo)

    placement_markers = set(photos_by_marker) | {article_obj.publicite_apres_paragraphe}
    placement_markers.discard(None)
    explicit_markers = {
        int(line.strip())
        for line in article_obj.contenu.splitlines()
        if line.strip().isdigit() and int(line.strip()) in placement_markers
    }

    blocks = []
    paragraph_position = 0
    placed_photo_ids = set()
    advertisement_is_inline = False

    def place_marker(marker):
        nonlocal advertisement_is_inline
        for photo in photos_by_marker.get(marker, []):
            if photo.id in placed_photo_ids:
                continue
            blocks.append({"type": "photo", "photo": photo})
            placed_photo_ids.add(photo.id)
        if article_obj.publicite_apres_paragraphe == marker:
            blocks.append({"type": "advertisement"})
            advertisement_is_inline = True

    for line in article_obj.contenu.splitlines():
        paragraph = line.strip()
        if not paragraph:
            continue

        if paragraph.isdigit() and int(paragraph) in placement_markers:
            place_marker(int(paragraph))
            continue

        paragraph_position += 1
        blocks.append({"type": "paragraph", "text": paragraph})
        if paragraph_position not in explicit_markers:
            place_marker(paragraph_position)

    for marker in sorted(photos_by_marker):
        for photo in photos_by_marker[marker]:
            if photo.id not in placed_photo_ids:
                blocks.append({"type": "photo", "photo": photo})
                placed_photo_ids.add(photo.id)

    if (
        article_obj.publicite_apres_paragraphe
        and not advertisement_is_inline
    ):
        blocks.append({"type": "advertisement"})
        advertisement_is_inline = True

    return blocks, gallery_photos, advertisement_is_inline


def accueil(request):
    articles_recents = list(_articles_publies().prefetch_related("photos")[:7])
    article_principal = articles_recents[0] if articles_recents else None
    articles = articles_recents[1:7]
    categories = Categorie.objects.all()[:4]
    info_du_jour = InfoDuJour.objects.filter(publie=True).first()
    question_du_jour = _question_du_jour()
    nouvelles_en_bref = _nouvelles_en_bref()
    publicites = DemandePublicite.objects.filter(
        statut=DemandePublicite.STATUT_ACCEPTEE,
    )[:3]
    return render(
        request,
        "accueil.html",
        {
            "article_principal": article_principal,
            "articles": articles,
            "categories": categories,
            "date_du_jour": timezone.localdate(),
            "info_du_jour": info_du_jour,
            "publicites": publicites,
            "question_du_jour": question_du_jour,
            "nouvelles_en_bref": nouvelles_en_bref,
        },
    )


def robots_txt(request):
    site_url = settings.PUBLIC_SITE_URL.rstrip("/")
    lines = [
        "User-agent: *",
        "Allow: /",
        f"Sitemap: {site_url}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def aujourd_hui(request):
    info_du_jour = InfoDuJour.objects.filter(publie=True).first()
    question_du_jour = _question_du_jour()
    nouvelles_en_bref = _nouvelles_en_bref()
    articles_recents = _articles_publies().prefetch_related("photos")[:6]
    article_principal = articles_recents[0] if articles_recents else None
    articles_secondaires = articles_recents[1:6] if articles_recents else []
    publicites = DemandePublicite.objects.filter(
        statut=DemandePublicite.STATUT_ACCEPTEE,
    )[:3]
    date_du_jour = timezone.localdate()
    capsules = [
        {
            "titre": "Nouvelles du jour",
            "texte": "Les articles les plus recents publies par SEAKE JOURNAL.",
            "lien": "articles",
            "bouton": "Lire les nouvelles",
        },
        {
            "titre": "Coupons et aubaines",
            "texte": "Offres locales, annonces, rabais et commerces a decouvrir.",
            "lien": "coupons",
            "bouton": "Voir les coupons",
        },
        {
            "titre": "Publicites locales",
            "texte": "Maisons, logements, services, restaurants, outils et annonces client.",
            "lien": "publicite",
            "bouton": "Voir les annonces",
        },
        {
            "titre": "Cours couleur",
            "texte": "Livre couleur SEAKE, nuancier, encres, foil, papier et prépresse.",
            "lien": "color_control",
            "bouton": "Apprendre",
        },
    ]
    return render(
        request,
        "aujourd_hui.html",
        {
            "article_principal": article_principal,
            "articles_secondaires": articles_secondaires,
            "info_du_jour": info_du_jour,
            "question_du_jour": question_du_jour,
            "nouvelles_en_bref": nouvelles_en_bref,
            "publicites": publicites,
            "date_du_jour": date_du_jour,
            "capsules": capsules,
        },
    )


def articles(request):
    return render(request, "articles.html", {"articles": _articles_publies()})


def magazines(request):
    numeros = NumeroMagazine.objects.filter(publie=True).prefetch_related(
        "articles__categorie"
    )
    numero_vedette = numeros.first()
    archives = numeros[1:]
    return render(
        request,
        "magazines.html",
        {
            "numero_vedette": numero_vedette,
            "archives": archives,
        },
    )


def magazine(request, slug):
    numero = get_object_or_404(
        NumeroMagazine.objects.prefetch_related("articles__categorie"),
        slug=slug,
        publie=True,
    )
    return render(request, "magazine.html", {"numero": numero})


def abonnement(request):
    if request.method == "POST":
        form = AbonneForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Merci. Votre abonnement a ete ajoute a SEAKE JOURNAL.",
            )
            return redirect("abonnement")
    else:
        form = AbonneForm()

    articles_recents = _articles_publies()[:3]
    return render(
        request,
        "abonnement.html",
        {
            "form": form,
            "articles_recents": articles_recents,
        },
    )


def sondage_election(request):
    return redirect("question_du_jour", permanent=True)


def question_du_jour(request):
    question = _question_du_jour()
    form = QuestionDuJourForm(question, request.POST or None) if question else None

    if question and request.method == "POST" and form.is_valid():
        if not request.session.session_key:
            request.session.create()
        _, created = ReponseQuestionDuJour.objects.get_or_create(
            question=question,
            session=request.session.session_key,
            defaults={"choix": form.cleaned_data["choix"]},
        )
        if created:
            messages.success(request, "Merci. Votre reponse a ete enregistree.")
        else:
            messages.info(request, "Vous avez deja repondu a cette question.")
        return redirect("question_du_jour")

    articles_recents = _articles_publies()[:3]
    return render(
        request,
        "question_du_jour.html",
        {
            "question": question,
            "form": form,
            "articles_recents": articles_recents,
        },
    )


def ecran_actualites(request):
    articles = _articles_publies().prefetch_related("photos")[:12]
    publicites = [
        {
            "titre": "Votre entreprise ici",
            "texte": "Contactez SEAKE JOURNAL pour annoncer vos services sur nos ecrans.",
            "lien": "https://site.seakejournal.com/publicite/demande/",
        },
        {
            "titre": "Abonnez-vous a SEAKE JOURNAL",
            "texte": "Recevez des articles clairs sur l'actualite locale, nationale et internationale.",
            "lien": "https://www.seakejournal.com/",
        },
    ]
    return render(
        request,
        "ecran_actualites.html",
        {
            "articles": articles,
            "publicites": publicites,
        },
    )


def article(request, slug):
    article_obj = get_object_or_404(
        _articles_publies().prefetch_related("photos"),
        slug=slug,
    )
    if request.method == "POST":
        commentaire_form = CommentaireForm(request.POST)
        if commentaire_form.is_valid():
            commentaire = commentaire_form.save(commit=False)
            commentaire.article = article_obj
            commentaire.save()
            messages.success(
                request,
                "Merci. Votre commentaire sera visible apres verification.",
            )
            return redirect(article_obj.get_absolute_url())
    else:
        commentaire_form = CommentaireForm()

    articles_lies = (
        _articles_publies()
        .filter(categorie=article_obj.categorie)
        .exclude(pk=article_obj.pk)[:3]
    )
    commentaires = article_obj.commentaires.filter(approuve=True)
    article_blocks, gallery_photos, advertisement_is_inline = _article_layout(
        article_obj
    )
    return render(
        request,
        "article.html",
        {
            "article": article_obj,
            "articles_lies": articles_lies,
            "commentaire_form": commentaire_form,
            "commentaires": commentaires,
            "article_url": request.build_absolute_uri(article_obj.get_absolute_url()),
            "article_blocks": article_blocks,
            "gallery_photos": gallery_photos,
            "advertisement_is_inline": advertisement_is_inline,
        },
    )


def categories(request):
    categories_list = Categorie.objects.prefetch_related("articles")
    return render(request, "categories.html", {"categories": categories_list})


def categorie(request, slug):
    categorie_obj = get_object_or_404(Categorie, slug=slug)
    articles_categorie = _articles_publies().filter(categorie=categorie_obj)
    return render(
        request,
        "categorie.html",
        {"categorie": categorie_obj, "articles": articles_categorie},
    )


def contact(request):
    return render(request, "contact.html")


def boutique(request):
    panier = request.session.get("boutique_panier", {})
    action = request.POST.get("action")
    if action == "ajouter_petit_commerce":
        for code, quantite in ENSEMBLE_PETIT_COMMERCE.items():
            panier.setdefault(code, quantite)
        request.session["boutique_panier"] = panier
        return redirect(f"{request.path}#panier")

    if action in {"ajouter", "modifier", "retirer"}:
        code = request.POST.get("modele")
        if code not in CATALOGUE or (action != "ajouter" and code not in panier):
            return HttpResponse(status=400)
        if action == "retirer":
            del panier[code]
        else:
            try:
                quantite = forms.IntegerField(min_value=1, max_value=2147483647).clean(
                    request.POST.get("quantite", "1")
                )
            except forms.ValidationError:
                messages.error(request, "Saisissez une quantit\u00e9 enti\u00e8re et positive.")
                return redirect(f"{request.path}#panier")
            if action == "ajouter":
                panier.setdefault(code, quantite)
            else:
                panier[code] = quantite
        request.session["boutique_panier"] = panier
        return redirect(f"{request.path}#panier")

    lignes = [ligne_panier(code, quantite) for code, quantite in panier.items() if code in CATALOGUE]
    devis_panier = DevisPanierForm(request.POST if action == "devis_panier" else None)
    if action == "devis_panier":
        form = DemandeDevisForm()
        if devis_panier.is_valid():
            if not lignes:
                devis_panier.add_error(None, "Votre panier est vide.")
            elif panier.get("sur-mesure") and not devis_panier.cleaned_data["description"]:
                devis_panier.add_error("description", "D\u00e9crivez votre projet sur mesure.")
            else:
                champs = {name: devis_panier.cleaned_data[name] for name in devis_panier.Meta.fields}
                reference = uuid4()
                with transaction.atomic():
                    DemandeDevis.objects.bulk_create([
                        DemandeDevis(
                            **champs, produit=ligne["produit"], modele=ligne["modele"],
                            quantite=ligne["quantite"], reference_panier=reference,
                        )
                        for ligne in lignes
                    ])
                request.session.pop("boutique_panier", None)
                messages.success(request, "Votre demande de devis a bien \u00e9t\u00e9 re\u00e7ue.")
                return redirect("boutique")
    elif request.method == "POST":
        form = DemandeDevisForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre demande de devis a bien \u00e9t\u00e9 re\u00e7ue.")
            return redirect("boutique")
    else:
        produit = request.GET.get("produit")
        initial = {"produit": produit} if produit in DemandeDevis.Produit.values else {}
        form = DemandeDevisForm(initial=initial)
    return render(request, "boutique.html", {
        "form": form,
        "collections": collections(),
        "lignes": lignes,
        "devis_panier": devis_panier,
        "ensemble_petit_commerce": [
            ligne_panier(code, quantite) for code, quantite in ENSEMBLE_PETIT_COMMERCE.items()
        ],
    })


def a_propos(request):
    return render(request, "a_propos.html")


def impression(request):
    articles = _articles_publies()[:10]
    page1_publicite = DemandePublicite.objects.filter(
        type_produit=DemandePublicite.TYPE_PREMIERE_PAGE,
        statut=DemandePublicite.STATUT_ACCEPTEE,
    ).first()
    return render(
        request,
        "impression.html",
        {
            "articles": articles,
            "page1_publicite": page1_publicite,
        },
    )


def publicite(request):
    publicites_approuvees = DemandePublicite.objects.filter(
        statut=DemandePublicite.STATUT_ACCEPTEE,
    )[:12]
    return render(
        request,
        "publicite.html",
        {"publicites_approuvees": publicites_approuvees},
    )


def demande_publicite(request):
    if request.method == "POST":
        form = DemandePubliciteForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Votre demande a ete envoyee. SEAKE JOURNAL vous contactera bientot.",
            )
            return redirect("demande_publicite")
    else:
        form = DemandePubliciteForm()

    return render(request, "demande_publicite.html", {"form": form})


def coupons(request):
    return render(request, "coupons.html")


def reseaux_sociaux(request):
    articles = _articles_publies()[:6]
    return render(request, "reseaux_sociaux.html", {"articles": articles})


def color_control(request):
    echantillons = EchantillonCouleur.objects.all()[:12]
    return render(
        request,
        "color_control.html",
        {"echantillons": echantillons},
    )


def color_control_courses(request):
    return render(request, "color_control_courses.html")


def color_control_swatches(request):
    selection = request.GET.get("famille", "jaunes")
    if selection not in FAMILLES:
        selection = "jaunes"
    recherche = request.GET.get("q", "").strip()[:80]
    _, teintes = FAMILLES[selection]
    planches = [
        (cle, f"{numero:02d}", palette[0][0], palette[-1][0])
        for numero, (cle, (_, palette)) in enumerate(FAMILLES.items(), start=1)
    ]
    index = list(FAMILLES).index(selection)
    titre = f"Planche {planches[index][1]}"
    if recherche:
        titre, teintes = "R\u00e9sultats de recherche", rechercher_teintes(recherche)
    return render(request, "color_control_swatches.html", {
        "planches": planches,
        "selection": selection if not recherche else "",
        "recherche": recherche,
        "titre": titre,
        "teintes": teintes,
        "nombre_teintes": sum(len(palette) for _, palette in FAMILLES.values()),
        "premier_code": planches[0][2],
        "dernier_code": planches[-1][3],
        "precedente": planches[index - 1] if index > 0 else None,
        "suivante": planches[index + 1] if index + 1 < len(planches) else None,
    })


def color_control_pantone(request):
    return render(request, "color_control_pantone.html")


def color_control_studio(request):
    return render(request, "color_control_studio.html")


def color_control_phone_scan(request):
    return render(request, "color_control_phone_scan.html")


def color_control_sample_timer(request):
    return render(request, "color_control_sample_timer.html")

# Create your views here.
