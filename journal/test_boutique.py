from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import DemandeDevis


class BoutiqueTests(TestCase):
    def test_color_instrument_and_training_quote_options(self):
        response = self.client.get(self.url)
        self.assertContains(response, "ColorSet, Master Color ou IQC")
        self.assertContains(response, f'href="{self.url}?produit=instru_form#devis"')
        response = self.client.get(self.url, {"produit": "instru_form"})
        self.assertContains(response, '<details id="devis" open>')
        self.assertEqual(response.context["form"]["produit"].value(), "instru_form")

        for produit in (DemandeDevis.Produit.INSTRUMENT, DemandeDevis.Produit.FORMATION,
                        DemandeDevis.Produit.INSTRU_FORM):
            with self.subTest(produit=produit):
                self.assertRedirects(
                    self.client.post(self.url, {**self.demande, "produit": produit}),
                    self.url,
                )
                self.assertTrue(DemandeDevis.objects.filter(produit=produit).exists())

    def test_color_samples_from_swatch_book_to_quote(self):
        self.assertContains(
            self.client.get(reverse("color_control_swatches")),
            f'href="{self.url}#echantillons-couleur"',
        )
        self.assertContains(self.client.get(self.url), 'id="echantillons-couleur"')
        for code in ("couleur-epreuve", "couleur-peinture", "couleur-conseil"):
            self.client.post(self.url, {"action": "ajouter", "modele": code})
        self.assertContains(self.client.get(self.url), "Panier de devis (3)")
        self.assertRedirects(self.client.post(
            self.url, {**self.demande, "action": "devis_panier", "description": "SEAKE-126."},
        ), self.url)
        self.assertEqual(DemandeDevis.objects.filter(
            produit=DemandeDevis.Produit.ECHANTILLONS, description="SEAKE-126.",
        ).count(), 3)
        DemandeDevis.objects.create(**self.demande)
        self.client.force_login(get_user_model().objects.create_superuser("admin"))
        admin_url = reverse("admin:journal_demandedevis_changelist")
        for filtre in ({"q": "SEAKE-126"}, {"produit__exact": "echantillons"}):
            response = self.client.get(admin_url, filtre)
            self.assertContains(response, "Voir le panier", count=3)
            self.assertEqual(response.context["cl"].result_count, 3)

    def setUp(self):
        cache.clear()
        self.url = reverse("boutique")
        self.demande = {
            "nom": "Camille",
            "courriel": "camille@example.com",
            "produit": "etiquettes",
            "quantite": 25,
            "date_souhaitee": "2026-12-15",
            "description": "Etiquettes pour des boites-cadeaux.",
        }

    def test_offre_preselects_product_and_form_has_six_visible_fields(self):
        response = self.client.get(self.url, {"produit": "etiquettes"})
        self.assertContains(response, "La boutique SEAKE")
        form = response.context["form"]
        self.assertEqual(form["produit"].value(), "etiquettes")
        self.assertEqual([field.name for field in form.visible_fields()], list(self.demande))

    def test_bundle_adds_models_without_overwriting_existing_quantities(self):
        self.assertContains(self.client.get(self.url), "Demander un devis pour cet ensemble")
        for code, quantite in (("carte-classique", 75), ("affiche", 2)):
            self.client.post(self.url, {"action": "ajouter", "modele": code, "quantite": quantite})
        for _ in range(2):
            self.assertRedirects(
                self.client.post(self.url, {"action": "ajouter_petit_commerce"}),
                self.url + "#panier",
            )
        self.assertEqual(self.client.session["boutique_panier"], {
            "carte-classique": 75, "feuille-ronde": 10, "carte-merci-commerce": 50, "affiche": 2,
        })
        self.assertFalse(DemandeDevis.objects.exists())
        self.assertRedirects(
            self.client.post(self.url, {**self.demande, "action": "devis_panier"}),
            self.url,
        )
        self.assertEqual(DemandeDevis.objects.get(produit="merci").quantite, 50)

    def test_valid_request_is_saved_and_only_visible_in_admin(self):
        response = self.client.post(self.url, self.demande, follow=True)
        self.assertRedirects(response, self.url)
        demande = DemandeDevis.objects.get()
        self.assertEqual(demande.quantite, 25)
        self.assertEqual(demande.date_souhaitee.isoformat(), "2026-12-15")
        self.assertNotContains(response, self.demande["courriel"])
        admin_url = reverse("admin:journal_demandedevis_change", args=[demande.pk])
        self.assertEqual(self.client.get(admin_url).status_code, 302)
        self.client.force_login(get_user_model().objects.create_superuser("admin"))
        self.assertContains(self.client.get(admin_url), self.demande["courriel"])

    def test_rejects_invalid_quantity_unknown_product_and_spam(self):
        for invalid in ({"quantite": 0}, {"produit": "autre"}, {"website": "spam"}):
            with self.subTest(invalid=invalid):
                response = self.client.post(self.url, {**self.demande, **invalid})
                self.assertEqual(response.status_code, 200)
                self.assertFalse(DemandeDevis.objects.exists())

    def test_cart_updates_and_saves_one_grouped_request(self):
        for code in ("etiquette-ronde", "carte-classique", "depliant-double"):
            self.assertRedirects(
                self.client.post(self.url, {"action": "ajouter", "modele": code}),
                self.url + "#panier",
            )
        self.client.post(self.url, {"action": "retirer", "modele": "depliant-double"})
        self.client.post(self.url, {
            "action": "modifier", "modele": "etiquette-ronde", "quantite": 50,
        })
        self.client.post(self.url, {"action": "ajouter", "modele": "etiquette-ronde"})
        self.assertContains(self.client.get(self.url), "Panier de devis (2)")
        self.assertFalse(DemandeDevis.objects.exists())

        self.assertRedirects(
            self.client.post(self.url, {**self.demande, "action": "devis_panier"}),
            self.url,
        )
        items = {item.produit: item for item in DemandeDevis.objects.all()}
        self.assertEqual(set(items), {"etiquettes", "cartes"})
        self.assertEqual(items["etiquettes"].quantite, 50)
        self.assertEqual(items["etiquettes"].modele, "Logo rond en rouleau")
        self.assertIsNotNone(items["cartes"].reference_panier)
        self.assertEqual(items["cartes"].reference_panier, items["etiquettes"].reference_panier)
        self.assertNotIn("boutique_panier", self.client.session)

    def test_cart_rejects_unknown_models_invalid_quantity_and_empty_checkout(self):
        self.assertEqual(
            self.client.post(self.url, {"action": "ajouter", "modele": "inconnu"}).status_code,
            400,
        )
        self.client.post(self.url, {"action": "ajouter", "modele": "affiche", "quantite": "0"})
        response = self.client.post(self.url, {**self.demande, "action": "devis_panier"})
        self.assertContains(response, "Votre panier est vide.")
        self.assertFalse(DemandeDevis.objects.exists())

    def test_illustrated_models_are_selectable(self):
        response = self.client.get(self.url)
        for filename in ("boutique-rouleaux", "boutique-atelier", "boutique-papeterie"):
            self.assertContains(response, filename)
        self.assertContains(response, 'value="atelier-inspection"')
        self.client.post(self.url, {"action": "ajouter", "modele": "atelier-inspection"})
        self.assertContains(self.client.get(self.url), "Panier de devis (1)")

    def test_wedding_items_keep_separate_quantities(self):
        response = self.client.get(self.url)
        self.assertContains(response, "boutique-mariage")
        for code in ("faire-part", "reponse", "merci", "menu", "marque-place"):
            self.assertContains(response, f'value="mariage-{code}"')

        for code, quantite in (("mariage-faire-part", 60), ("mariage-menu", 8)):
            self.client.post(self.url, {"action": "ajouter", "modele": code, "quantite": quantite})
        self.assertRedirects(
            self.client.post(self.url, {**self.demande, "action": "devis_panier"}),
            self.url,
        )
        items = DemandeDevis.objects.filter(produit=DemandeDevis.Produit.MARIAGE)
        self.assertEqual(dict(items.values_list("modele", "quantite")), {
            "Faire-part de mariage": 60, "Menu de table": 8,
        })
        self.assertEqual(items.values("reference_panier").order_by().distinct().count(), 1)

    def test_sheets_and_personalized_gifts_share_one_request(self):
        for code in ("feuille-ronde", "chandail-imprime", "bougie-etiquette", "sac-toile"):
            self.client.post(self.url, {"action": "ajouter", "modele": code, "quantite": 10})
        response = self.client.get(self.url)
        self.assertContains(response, "boutique-feuilles")
        self.assertContains(response, "boutique-cadeaux")
        self.assertContains(response, "(feuilles)")
        self.assertRedirects(
            self.client.post(self.url, {**self.demande, "action": "devis_panier"}),
            self.url,
        )
        items = DemandeDevis.objects.all()
        self.assertEqual(set(items.values_list("produit", flat=True)), {
            "etiquettes", "chandails", "bougies", "sacs",
        })
        self.assertEqual(items.values("reference_panier").order_by().distinct().count(), 1)

        reference = items.first().reference_panier
        DemandeDevis.objects.create(
            nom="Autre client", courriel="autre@example.com", produit="cartes", quantite=5,
        )
        self.client.force_login(get_user_model().objects.create_superuser("admin"))
        admin_url = reverse("admin:journal_demandedevis_changelist")
        self.assertContains(self.client.get(admin_url), f"reference_panier__exact={reference}")
        response = self.client.get(admin_url, {"reference_panier__exact": reference})
        self.assertContains(response, "Bougie en pot avec")
        self.assertNotContains(response, "Autre client")
        self.assertEqual(response.context["cl"].result_count, 4)

    def test_custom_cart_item_requires_description(self):
        self.client.post(self.url, {"action": "ajouter", "modele": "sur-mesure"})
        response = self.client.post(
            self.url, {**self.demande, "action": "devis_panier", "description": ""},
        )
        self.assertContains(response, "D\u00e9crivez votre projet sur mesure.")
        self.assertFalse(DemandeDevis.objects.exists())
