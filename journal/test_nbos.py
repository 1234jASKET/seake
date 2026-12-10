import datetime
from base64 import b64decode
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import AlerteNBOS, OffreNBOS
from .nbos import OffreForm


@override_settings(NBOS_ALERTS_ENABLED=True, NBOS_BASE_URL="https://site.seakejournal.com")
class NBOSTests(TestCase):
    def test_confirmation_envoi_et_retrait(self):
        cache.clear()
        url = reverse("nbos")
        self.assertContains(self.client.get(reverse("boutique")), url)
        self.assertContains(self.client.get(url), "<h1>Alertes NB</h1>")
        self.assertContains(self.client.get(url), "<p>L&rsquo;IA NBOS</p>", html=True)
        self.assertRedirects(self.client.post(url, {
            "courriel": "Test@example.com", "modele": "instrument",
        }), url)
        self.assertFalse(AlerteNBOS.objects.exists())
        self.assertEqual(mail.outbox[0].subject, "Confirmez votre alerte NB")
        confirmation = urlsplit(mail.outbox[0].body.splitlines()[1]).path
        self.assertEqual(self.client.get(confirmation).status_code, 200)
        self.assertFalse(AlerteNBOS.objects.exists())
        self.assertRedirects(self.client.post(confirmation), url)
        self.assertEqual(AlerteNBOS.objects.get().courriel, "test@example.com")
        aujourdhui = timezone.localdate()
        champs = {"modele": "instrument", "coupon": "NBOS10", "conditions": "Sur un appareil."}
        OffreNBOS.objects.create(**champs, titre="Offre active", publiee=True, expiration=aujourdhui)
        OffreNBOS.objects.create(**champs, titre="Offre expiree", publiee=True,
                                 expiration=aujourdhui - datetime.timedelta(days=1))
        OffreNBOS.objects.create(**champs, titre="Offre privee", expiration=aujourdhui)
        OffreNBOS.objects.create(titre="Formation seule", modele="formation", coupon="FORMATION",
                                 conditions="Sur une formation.", expiration=aujourdhui, publiee=True)
        self.assertContains(self.client.get(url), "Offre active")
        self.assertNotContains(self.client.get(url), "Offre expiree")
        call_command("envoyer_alertes_nbos")
        call_command("envoyer_alertes_nbos")
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(mail.outbox[1].subject, "Nouvelle offre NB")
        self.assertIn("NBOS10", mail.outbox[1].body)
        retrait = urlsplit(mail.outbox[1].body.splitlines()[-1].split(" : ", 1)[1]).path
        self.assertEqual(self.client.get(retrait).status_code, 200)
        self.assertTrue(AlerteNBOS.objects.exists())
        self.assertRedirects(self.client.post(retrait), url)
        self.assertFalse(AlerteNBOS.objects.exists())

    def test_photo_dans_admin_et_sur_offre_publique(self):
        self.client.force_login(get_user_model().objects.create_superuser("admin"))
        url = reverse("admin:journal_offrenbos_add")
        self.assertContains(self.client.get(url), 'name="photo"')
        champs = {
            "modele": "instrument", "titre": "Offre avec photo", "coupon": "NB10",
            "conditions": "Sur un appareil.", "expiration": timezone.localdate(),
            "publiee": "on", "_save": "Enregistrer",
        }
        photo = SimpleUploadedFile("instrument.gif", b64decode(
            "R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
        ))
        with TemporaryDirectory() as media, self.settings(MEDIA_ROOT=media):
            self.assertEqual(self.client.post(url, {**champs, "photo": photo}).status_code, 302)
            offre = OffreNBOS.objects.get()
            self.assertContains(self.client.get(reverse("nbos")), f'src="{offre.photo.url}"')
            offre.publiee = False
            offre.save()
            self.assertNotContains(self.client.get(reverse("nbos")), offre.photo.url)

    def test_prix_et_coupon(self):
        champs = {"modele": "instrument", "titre": "Promo", "conditions": "Prix par appareil.",
                  "expiration": timezone.localdate()}
        self.assertFalse(OffreForm(champs).is_valid())
        self.assertFalse(OffreForm({**champs, "prix_regulier": "50", "prix_offre": "60"}).is_valid())
        self.assertTrue(OffreForm({**champs, "prix_regulier": "60", "prix_offre": "50"}).is_valid())
        self.assertTrue(OffreForm({**champs, "coupon": "NBOS10"}).is_valid())

    @override_settings(NBOS_ALERTS_ENABLED=False)
    def test_inscription_desactivee_sans_configuration(self):
        self.client.post(reverse("nbos"), {"courriel": "test@example.com", "modele": "instrument"})
        self.assertFalse(mail.outbox)
        self.assertFalse(AlerteNBOS.objects.exists())
