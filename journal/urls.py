from django.urls import path

from . import nbos, views
from .feeds import ArticlesFeed

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("ca", views.accueil, name="accueil_ca"),
    path("ca/", views.accueil, name="accueil_ca_slash"),
    path("aujourdhui/", views.aujourd_hui, name="aujourd_hui"),
    path("abonnement/", views.abonnement, name="abonnement"),
    path("question-du-jour/", views.question_du_jour, name="question_du_jour"),
    path("sondage-election/", views.sondage_election, name="sondage_election"),
    path("articles/", views.articles, name="articles"),
    path("magazine/", views.magazines, name="magazines"),
    path("magazine/<slug:slug>/", views.magazine, name="magazine"),
    path("ecran/", views.ecran_actualites, name="ecran_actualites"),
    path("articles/<slug:slug>/", views.article, name="article"),
    path("categories/", views.categories, name="categories"),
    path("categories/<slug:slug>/", views.categorie, name="categorie"),
    path("contact/", views.contact, name="contact"),
    path("boutique/", views.boutique, name="boutique"),
    path("boutique/nbos/", nbos.nbos, name="nbos"),
    path("boutique/nbos/<slug:action>/<str:token>/", nbos.nbos_action, name="nbos_action"),
    path("a-propos/", views.a_propos, name="a_propos"),
    path("impression/", views.impression, name="impression"),
    path("publicite/", views.publicite, name="publicite"),
    path("publicite/demande/", views.demande_publicite, name="demande_publicite"),
    path("coupons/", views.coupons, name="coupons"),
    path("reseaux-sociaux/", views.reseaux_sociaux, name="reseaux_sociaux"),
    path("color-control/", views.color_control, name="color_control"),
    path("color-control/cours/", views.color_control_courses, name="color_control_courses"),
    path("color-control/nuancier/", views.color_control_swatches, name="color_control_swatches"),
    path("color-control/pantone/", views.color_control_pantone, name="color_control_pantone"),
    path("color-control/studio/", views.color_control_studio, name="color_control_studio"),
    path("color-control/phone-scan/", views.color_control_phone_scan, name="color_control_phone_scan"),
    path("color-control/sample-timer/", views.color_control_sample_timer, name="color_control_sample_timer"),
    path("flux/rss/", ArticlesFeed(), name="articles_feed"),
]
