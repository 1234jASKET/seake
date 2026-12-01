from django import forms

from .models import (
    Abonne,
    Commentaire,
    DemandeDevis,
    DemandePublicite,
    ReponseSondageElection,
)


class SpamProtectedFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["website"] = forms.CharField(
            required=False,
            label="",
            widget=forms.HiddenInput(
                attrs={"autocomplete": "off", "tabindex": "-1"}
            ),
        )

    def clean_website(self):
        value = self.cleaned_data.get("website", "")
        if value:
            raise forms.ValidationError("Envoi refuse.")
        return value


class QuestionDuJourForm(forms.Form):
    choix = forms.TypedChoiceField(
        label="Votre reponse",
        choices=(),
        coerce=int,
        empty_value=None,
        widget=forms.RadioSelect,
    )

    def __init__(self, question, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["choix"].choices = question.choix_disponibles()


class DemandeDevisForm(SpamProtectedFormMixin, forms.ModelForm):
    quantite = forms.IntegerField(label="Quantit\u00e9", min_value=1, max_value=2147483647)

    class Meta:
        model = DemandeDevis
        fields = ["nom", "courriel", "produit", "quantite", "date_souhaitee", "description"]
        labels = {
            "date_souhaitee": "Date souhait\u00e9e (facultative)",
            "description": "Description de la demande (facultative)",
        }
        widgets = {
            "date_souhaitee": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class DevisPanierForm(DemandeDevisForm):
    class Meta(DemandeDevisForm.Meta):
        fields = ["nom", "courriel", "date_souhaitee", "description"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop("quantite")


class DemandePubliciteForm(SpamProtectedFormMixin, forms.ModelForm):
    class Meta:
        model = DemandePublicite
        fields = [
            "nom_client",
            "nom_entreprise",
            "email",
            "telephone",
            "type_produit",
            "budget",
            "date_souhaitee",
            "photo",
            "video",
            "message",
        ]
        widgets = {
            "date_souhaitee": forms.DateInput(attrs={"type": "date"}),
            "message": forms.Textarea(
                attrs={
                    "rows": 6,
                    "placeholder": "Expliquez votre besoin: texte de l'annonce, coupon, date de publication, reseaux sociaux, etc.",
                }
            ),
        }
        labels = {
            "nom_client": "Votre nom",
            "nom_entreprise": "Nom de l'entreprise",
            "email": "Email",
            "telephone": "Telephone",
            "type_produit": "Produit souhaite",
            "budget": "Budget approximatif",
            "date_souhaitee": "Date souhaitee",
            "photo": "Photo de la publicite",
            "video": "Video de la publicite",
            "message": "Message",
        }

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) > 5000:
            raise forms.ValidationError("Le message ne doit pas depasser 5 000 caracteres.")
        return message


class CommentaireForm(SpamProtectedFormMixin, forms.ModelForm):
    class Meta:
        model = Commentaire
        fields = ["nom", "email", "message"]
        widgets = {
            "message": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Ecrivez votre commentaire ou votre question.",
                }
            ),
        }
        labels = {
            "nom": "Votre nom",
            "email": "Email facultatif",
            "message": "Commentaire ou question",
        }

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) > 3000:
            raise forms.ValidationError("Le commentaire ne doit pas depasser 3 000 caracteres.")
        return message


class AbonneForm(SpamProtectedFormMixin, forms.ModelForm):
    consentement = forms.BooleanField(
        required=True,
        label="J'accepte de recevoir les nouvelles et communications de SEAKE JOURNAL.",
    )

    class Meta:
        model = Abonne
        fields = [
            "nom",
            "email",
            "telephone",
            "ville",
            "souhaite_courriel",
            "souhaite_sms",
        ]
        labels = {
            "nom": "Votre nom",
            "email": "Email",
            "telephone": "Telephone",
            "ville": "Ville ou quartier",
            "souhaite_courriel": "Recevoir par courriel",
            "souhaite_sms": "Recevoir par texto",
        }

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        telephone = cleaned_data.get("telephone")
        if not email and not telephone:
            raise forms.ValidationError(
                "Ajoutez au moins un email ou un numero de telephone."
            )
        return cleaned_data


class ReponseSondageElectionForm(forms.ModelForm):
    consentement = forms.BooleanField(
        required=True,
        label=(
            "J'accepte que ma reponse anonyme soit utilisee pour un resume "
            "journalistique de SEAKE JOURNAL."
        ),
    )

    class Meta:
        model = ReponseSondageElection
        fields = [
            "region",
            "enjeu_important",
            "intention_vote",
            "certitude",
            "commentaire",
            "veut_resultats",
            "email",
        ]
        widgets = {
            "commentaire": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Votre commentaire facultatif.",
                }
            ),
            "intention_vote": forms.RadioSelect,
            "enjeu_important": forms.RadioSelect,
            "certitude": forms.RadioSelect,
        }
        labels = {
            "region": "Ville ou region",
            "enjeu_important": "Quel enjeu est le plus important pour vous?",
            "intention_vote": "Quel parti vous interesse le plus en ce moment?",
            "certitude": "Votre choix est-il certain?",
            "commentaire": "Commentaire facultatif",
            "veut_resultats": "Je veux recevoir les resultats",
            "email": "Email facultatif pour recevoir les resultats",
        }

    def clean(self):
        cleaned_data = super().clean()
        veut_resultats = cleaned_data.get("veut_resultats")
        email = cleaned_data.get("email")
        if veut_resultats and not email:
            raise forms.ValidationError(
                "Ajoutez votre email si vous voulez recevoir les resultats."
            )
        return cleaned_data
