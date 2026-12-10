from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand, CommandError

from journal.models import AlerteNBOS
from journal.nbos import SELECTION, cle, coordonnees, lien, offres_actives


class Command(BaseCommand):
    help = "Envoie les nouvelles offres NBOS aux abonnements confirmes."

    def handle(self, *args, **options):
        if not settings.NBOS_ALERTS_ENABLED:
            raise CommandError("Les alertes NBOS ne sont pas activees.")
        envoyees = 0
        for offre in offres_actives():
            abonnes = AlerteNBOS.objects.filter(modele=offre.modele).exclude(offres_envoyees=offre)
            for abonne in abonnes.iterator():
                retrait = lien("retirer", cle("retirer", {"pk": abonne.pk}))
                lignes = [SELECTION.get(offre.modele, offre.modele), offre.titre]
                if offre.prix_offre is not None:
                    lignes.append(f"Prix : {offre.prix_offre} $ CA (au lieu de {offre.prix_regulier} $ CA).")
                if offre.coupon:
                    lignes.append(f"Code : {offre.coupon}")
                lignes += [
                    offre.conditions,
                    f"Valide jusqu'au {offre.expiration:%d/%m/%Y} inclusivement.",
                    f"Offres NB : {settings.NBOS_BASE_URL.rstrip('/')}/boutique/nbos/",
                    *coordonnees(),
                    f"Se désinscrire : {retrait}",
                ]
                if send_mail("Nouvelle offre NB", "\n".join(lignes), None, [abonne.courriel]):
                    abonne.offres_envoyees.add(offre)
                    envoyees += 1
        self.stdout.write(f"Offres envoyees : {envoyees}")
