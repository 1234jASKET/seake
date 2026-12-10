from hashlib import sha256
from smtplib import SMTPException

from django import forms
from django.conf import settings
from django.contrib import messages
from django.core import signing
from django.core.cache import cache
from django.core.mail import send_mail
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .boutique import CATALOGUE
from .forms import SpamProtectedFormMixin
from .models import AlerteNBOS, OffreNBOS


MODELES = [(code, item[1]) for code, item in CATALOGUE.items()]
MODELES += [
    ("instrument", "Instrument de mesure de la couleur"),
    ("formation", "Formation en atelier"),
]
SELECTION = dict(MODELES)


class AlerteForm(SpamProtectedFormMixin, forms.Form):
    modele = forms.ChoiceField(label="Produit", choices=MODELES)
    courriel = forms.EmailField(label="Courriel")


class OffreForm(forms.ModelForm):
    modele = forms.ChoiceField(label="Produit", choices=MODELES)

    class Meta:
        model = OffreNBOS
        fields = "__all__"

    def clean(self):
        data = super().clean()
        normal, rabais = data.get("prix_regulier"), data.get("prix_offre")
        if normal is not None or rabais is not None:
            if normal is None or rabais is None or not 0 <= rabais < normal:
                raise forms.ValidationError("Indiquez deux prix valides, avec un prix d'offre plus bas.")
        elif not data.get("coupon"):
            raise forms.ValidationError("Indiquez un coupon ou un prix en baisse.")
        return data


def offres_actives():
    return OffreNBOS.objects.filter(publiee=True, expiration__gte=timezone.localdate())


def lien(action, token):
    return settings.NBOS_BASE_URL.rstrip("/") + reverse("nbos_action", args=[action, token])


def cle(action, donnees):
    return signing.dumps(donnees, salt=f"nbos-{action}")


def coordonnees():
    return [settings.NBOS_SENDER_NAME, settings.NBOS_MAILING_ADDRESS, settings.NBOS_BASE_URL]


@never_cache
@require_http_methods(["GET", "POST"])
def nbos(request):
    form = AlerteForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid() and settings.NBOS_ALERTS_ENABLED:
        donnees = {k: form.cleaned_data[k] for k in ("modele", "courriel")}
        donnees["courriel"] = donnees["courriel"].lower()
        url = lien("confirmer", cle("confirmer", donnees))
        empreinte = sha256(donnees["courriel"].encode()).hexdigest()
        limite = f"nbos:confirmation:{empreinte}"
        try:
            if cache.add(limite, True, timeout=60):
                send_mail(
                    "Confirmez votre alerte NB",
                    "\n".join([
                        f"Confirmez votre demande de courriels sur les offres de {SELECTION[donnees['modele']]} :",
                        url,
                        "",
                        *coordonnees(),
                    ]),
                    None, [donnees["courriel"]],
                )
        except (OSError, SMTPException):
            cache.delete(limite)
            form.add_error(None, "Courriel indisponible. Veuillez réessayer plus tard.")
        else:
            messages.success(request, "Consultez votre courriel pour confirmer l'alerte.")
            return redirect("nbos")
    return render(request, "nbos.html", {
        "form": form,
        "offres": offres_actives(),
        "alertes_actives": settings.NBOS_ALERTS_ENABLED,
        "expediteur": settings.NBOS_SENDER_NAME,
        "adresse_postale": settings.NBOS_MAILING_ADDRESS,
    })


@never_cache
@require_http_methods(["GET", "POST"])
def nbos_action(request, action, token):
    if action not in {"confirmer", "retirer"}:
        raise Http404
    try:
        donnees = signing.loads(
            token, salt=f"nbos-{action}", max_age=86400 if action == "confirmer" else None,
        )
    except signing.BadSignature:
        return render(request, "nbos_action.html", {"invalide": True}, status=400)
    if request.method == "POST":
        if action == "confirmer":
            AlerteNBOS.objects.get_or_create(**donnees)
            messages.success(request, "Votre alerte NB est active.")
        else:
            AlerteNBOS.objects.filter(pk=donnees["pk"]).delete()
            messages.success(request, "Votre alerte NB est désactivée.")
        return redirect("nbos")
    return render(request, "nbos_action.html", {"confirmation": action == "confirmer"})
