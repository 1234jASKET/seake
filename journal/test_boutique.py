from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import DemandeDevis


class BoutiqueTests(TestCase):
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
