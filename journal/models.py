from django.db import models
from django.urls import reverse
from django.core.validators import FileExtensionValidator
from django.utils import timezone
import math

from .validators import validate_image_file, validate_pdf_file, validate_video_file


image_file_validator = FileExtensionValidator(
    allowed_extensions=["jpg", "jpeg", "png", "webp", "avif", "gif"],
    message="Ajoutez une image valide: JPG, PNG, WEBP, AVIF ou GIF.",
)


video_file_validator = FileExtensionValidator(
    allowed_extensions=["mp4", "webm", "mov", "m4v"],
    message="Ajoutez une video valide: MP4, WEBM, MOV ou M4V.",
)


pdf_file_validator = FileExtensionValidator(
    allowed_extensions=["pdf"],
    message="Ajoutez un fichier PDF valide.",
)


class Categorie(models.Model):
    nom = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse("categorie", kwargs={"slug": self.slug})


class Article(models.Model):
    titre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.CASCADE,
        related_name="articles",
    )
    resume = models.CharField(max_length=280)
    contenu = models.TextField()
    auteur = models.CharField(max_length=120, default="Equipe SEAKE JOURNAL")
    image = models.FileField(
        upload_to="articles/",
        blank=True,
        validators=[image_file_validator, validate_image_file],
    )
    publicite_titre = models.CharField(max_length=160, blank=True)
    publicite_texte = models.TextField(blank=True)
    publicite_image = models.FileField(
        upload_to="articles/publicites/",
        blank=True,
        validators=[image_file_validator, validate_image_file],
    )
    publicite_lien = models.URLField(blank=True)
    publicite_bouton = models.CharField(max_length=80, blank=True)
    publicite_apres_paragraphe = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        help_text=(
            "Numero du paragraphe apres lequel afficher la publicite. "
            "Laissez vide pour l'afficher apres tout le texte."
        ),
    )
    publie = models.BooleanField(default=True)
    date_publication = models.DateTimeField(default=timezone.now)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date_publication"]

    def __str__(self):
        return self.titre

    def get_absolute_url(self):
        return reverse("article", kwargs={"slug": self.slug})


class NumeroMagazine(models.Model):
    FORMAT_TABLOID = "tabloid"
    FORMAT_BROADSHEET = "broadsheet"
    FORMAT_LETTRE = "lettre"
    FORMAT_PERSONNALISE = "personnalise"
    FORMAT_CHOICES = [
        (FORMAT_TABLOID, "Tabloid"),
        (FORMAT_BROADSHEET, "Grand format"),
        (FORMAT_LETTRE, "Lettre ou A4"),
        (FORMAT_PERSONNALISE, "Format personnalise"),
    ]

    titre = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    sous_titre = models.CharField(max_length=240, blank=True)
    numero_edition = models.CharField(
        max_length=60,
        help_text="Exemple: Volume 1, numero 1.",
    )
    date_publication = models.DateField(default=timezone.localdate)
    couverture = models.FileField(
        upload_to="magazines/couvertures/",
        blank=True,
        validators=[image_file_validator, validate_image_file],
    )
    editorial = models.TextField(blank=True)
    articles = models.ManyToManyField(
        Article,
        blank=True,
        related_name="numeros_magazine",
        help_text="Choisissez les articles inclus dans ce numero.",
    )
    nombre_pages = models.PositiveSmallIntegerField(default=8)
    format_papier = models.CharField(
        max_length=20,
        choices=FORMAT_CHOICES,
        default=FORMAT_TABLOID,
    )
    prix = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        blank=True,
        null=True,
    )
    pdf_numerique = models.FileField(
        upload_to="magazines/numeriques/",
        blank=True,
        validators=[pdf_file_validator, validate_pdf_file],
        help_text="PDF leger pour la lecture a l'ecran.",
    )
    pdf_presse = models.FileField(
        upload_to="magazines/presse/",
        blank=True,
        validators=[pdf_file_validator, validate_pdf_file],
        help_text="PDF haute resolution valide pour le prépresse.",
    )
    publie = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date_publication", "-date_creation"]
        verbose_name = "Numero de magazine"
        verbose_name_plural = "Numeros de magazine"

    def __str__(self):
        return f"{self.numero_edition} - {self.titre}"

    def get_absolute_url(self):
        return reverse("magazine", kwargs={"slug": self.slug})


class PhotoArticle(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="photos",
    )
    image = models.FileField(
        upload_to="articles/galerie/",
        validators=[image_file_validator, validate_image_file],
    )
    legende = models.CharField(max_length=180, blank=True)
    ordre = models.PositiveIntegerField(
        default=0,
        verbose_name="Ordre dans la galerie",
    )
    apres_paragraphe = models.PositiveSmallIntegerField(
        verbose_name="Afficher apres le paragraphe",
        blank=True,
        null=True,
        help_text=(
            "Exemple: 3 affiche la photo apres le 3e paragraphe. "
            "Pour un placement exact, ajoutez une ligne seule avec ce numero "
            "dans le texte de l'article. Laissez vide pour la galerie a la fin."
        ),
    )

    class Meta:
        ordering = ["ordre", "id"]

    def __str__(self):
        return self.legende or f"Photo pour {self.article}"


class DemandePublicite(models.Model):
    TYPE_PAGE = "page"
    TYPE_PREMIERE_PAGE = "premiere_page"
    TYPE_CARTE = "carte"
    TYPE_COUPON = "coupon"
    TYPE_RESEAUX = "reseaux"
    TYPE_CHOICES = [
        (TYPE_PAGE, "Page publicitaire"),
        (TYPE_PREMIERE_PAGE, "Demi-page premiere page"),
        (TYPE_CARTE, "Carte d'affaire"),
        (TYPE_COUPON, "Coupon rabais"),
        (TYPE_RESEAUX, "Campagne reseaux sociaux"),
    ]

    STATUT_NOUVELLE = "nouvelle"
    STATUT_CONTACTE = "contacte"
    STATUT_ACCEPTEE = "acceptee"
    STATUT_REFUSEE = "refusee"
    STATUT_CHOICES = [
        (STATUT_NOUVELLE, "Nouvelle"),
        (STATUT_CONTACTE, "Client contacte"),
        (STATUT_ACCEPTEE, "Acceptee"),
        (STATUT_REFUSEE, "Refusee"),
    ]

    nom_client = models.CharField(max_length=160)
    nom_entreprise = models.CharField(max_length=180, blank=True)
    email = models.EmailField()
    telephone = models.CharField(max_length=40, blank=True)
    type_produit = models.CharField(max_length=20, choices=TYPE_CHOICES)
    budget = models.CharField(max_length=80, blank=True)
    date_souhaitee = models.DateField(blank=True, null=True)
    photo = models.FileField(
        upload_to="demandes_publicites/",
        blank=True,
        validators=[image_file_validator, validate_image_file],
    )
    video = models.FileField(
        upload_to="demandes_publicites/videos/",
        blank=True,
        validators=[video_file_validator, validate_video_file],
    )
    message = models.TextField()
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default=STATUT_NOUVELLE,
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]

    def __str__(self):
        return f"{self.nom_client} - {self.get_type_produit_display()}"


class InfoDuJour(models.Model):
    titre = models.CharField(
        max_length=180,
        default="Aujourd'hui sur SEAKE",
    )
    sous_titre = models.TextField(
        blank=True,
        default=(
            "Les nouvelles, annonces, coupons, cours et services utiles au meme "
            "endroit pour garder la communaute branchee."
        ),
    )
    photo = models.FileField(
        upload_to="infos_du_jour/",
        blank=True,
        validators=[image_file_validator, validate_image_file],
        help_text="Photo principale pour la page Aujourd'hui sur SEAKE.",
    )
    meteo = models.CharField(max_length=220, blank=True)
    trafic = models.CharField(max_length=220, blank=True)
    evenement = models.CharField(max_length=220, blank=True)
    alerte = models.CharField(max_length=220, blank=True)
    message = models.TextField(blank=True)
    publie = models.BooleanField(default=True)
    date_affichage = models.DateField(default=timezone.localdate)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date_affichage", "-date_modification"]
        verbose_name = "Info du jour"
        verbose_name_plural = "Infos du jour"

    def __str__(self):
        return f"{self.date_affichage} - {self.titre}"


class EnBref(models.Model):
    titre = models.CharField(
        max_length=180,
        help_text="Titre court de la nouvelle urgente.",
    )
    texte = models.TextField(
        blank=True,
        help_text="Resume rapide en quelques phrases.",
    )
    photo = models.FileField(
        upload_to="en_bref/photos/",
        blank=True,
        validators=[image_file_validator, validate_image_file],
    )
    video = models.FileField(
        upload_to="en_bref/videos/",
        blank=True,
        validators=[video_file_validator, validate_video_file],
        help_text="Video MP4, WEBM, MOV ou M4V enregistree avec le telephone.",
    )
    lien = models.URLField(
        blank=True,
        help_text="Lien facultatif vers un article complet ou une source.",
    )
    urgent = models.BooleanField(default=False)
    publie = models.BooleanField(default=True)
    date_publication = models.DateTimeField(default=timezone.now)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date_publication", "-date_creation"]
        verbose_name = "En bref"
        verbose_name_plural = "En bref"

    def __str__(self):
        return self.titre


class Abonne(models.Model):
    SOURCE_SITE = "site"
    SOURCE_PAPIER = "papier"
    SOURCE_TELEPHONE = "telephone"
    SOURCE_CHOICES = [
        (SOURCE_SITE, "Site web"),
        (SOURCE_PAPIER, "Journal papier"),
        (SOURCE_TELEPHONE, "Telephone"),
    ]

    nom = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    telephone = models.CharField(max_length=40, blank=True)
    ville = models.CharField(max_length=120, blank=True)
    souhaite_courriel = models.BooleanField(default=True)
    souhaite_sms = models.BooleanField(default=False)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default=SOURCE_SITE)
    actif = models.BooleanField(default=True)
    note = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]
        verbose_name = "Abonne"
        verbose_name_plural = "Abonnes"

    def __str__(self):
        contact = self.email or self.telephone or "sans contact"
        return f"{self.nom} - {contact}"


class ReponseSondageElection(models.Model):
    ENJEU_SANTE = "sante"
    ENJEU_LOGEMENT = "logement"
    ENJEU_ECONOMIE = "economie"
    ENJEU_EDUCATION = "education"
    ENJEU_SECURITE = "securite"
    ENJEU_ENVIRONNEMENT = "environnement"
    ENJEU_AUTRE = "autre"
    ENJEU_CHOICES = [
        (ENJEU_SANTE, "Sante"),
        (ENJEU_LOGEMENT, "Logement"),
        (ENJEU_ECONOMIE, "Economie"),
        (ENJEU_EDUCATION, "Education"),
        (ENJEU_SECURITE, "Securite"),
        (ENJEU_ENVIRONNEMENT, "Environnement"),
        (ENJEU_AUTRE, "Autre"),
    ]

    PARTI_CAQ = "caq"
    PARTI_PLQ = "plq"
    PARTI_PQ = "pq"
    PARTI_QS = "qs"
    PARTI_PCQ = "pcq"
    PARTI_AUTRE = "autre"
    PARTI_INDECIS = "indecis"
    PARTI_PREFERE_PAS = "prefere_pas"
    PARTI_CHOICES = [
        (PARTI_CAQ, "CAQ"),
        (PARTI_PLQ, "Parti liberal du Quebec"),
        (PARTI_PQ, "Parti quebecois"),
        (PARTI_QS, "Quebec solidaire"),
        (PARTI_PCQ, "Parti conservateur du Quebec"),
        (PARTI_AUTRE, "Autre parti"),
        (PARTI_INDECIS, "Indecis"),
        (PARTI_PREFERE_PAS, "Je prefere ne pas repondre"),
    ]

    CERTITUDE_TRES = "tres"
    CERTITUDE_ASSEZ = "assez"
    CERTITUDE_PEU = "peu"
    CERTITUDE_INDECIS = "indecis"
    CERTITUDE_CHOICES = [
        (CERTITUDE_TRES, "Tres certain"),
        (CERTITUDE_ASSEZ, "Assez certain"),
        (CERTITUDE_PEU, "Pas encore certain"),
        (CERTITUDE_INDECIS, "Je suis encore indecis"),
    ]

    region = models.CharField(max_length=140)
    enjeu_important = models.CharField(max_length=30, choices=ENJEU_CHOICES)
    intention_vote = models.CharField(
        max_length=30,
        choices=PARTI_CHOICES,
        blank=True,
    )
    certitude = models.CharField(max_length=30, choices=CERTITUDE_CHOICES)
    commentaire = models.TextField(blank=True)
    veut_resultats = models.BooleanField(
        default=False,
        verbose_name="Souhaite recevoir les resultats",
    )
    email = models.EmailField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]
        verbose_name = "Reponse sondage election"
        verbose_name_plural = "Reponses sondage election"

    def __str__(self):
        return f"{self.region} - {self.get_enjeu_important_display()}"


class QuestionDuJour(models.Model):
    question = models.CharField(max_length=240)
    choix_1 = models.CharField(max_length=160)
    choix_2 = models.CharField(max_length=160)
    choix_3 = models.CharField(max_length=160, blank=True)
    choix_4 = models.CharField(max_length=160, blank=True)
    choix_5 = models.CharField(max_length=160, blank=True)
    choix_6 = models.CharField(max_length=160, blank=True)
    message = models.TextField(
        blank=True,
        help_text="Court texte affiche sous la question.",
    )
    active = models.BooleanField(default=True)
    date_affichage = models.DateField(default=timezone.localdate)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_affichage", "-date_creation"]
        verbose_name = "Question du jour"
        verbose_name_plural = "Questions du jour"

    def __str__(self):
        return f"{self.date_affichage} - {self.question}"

    def choix_disponibles(self):
        return [
            (index, texte)
            for index, texte in enumerate(
                [
                    self.choix_1,
                    self.choix_2,
                    self.choix_3,
                    self.choix_4,
                    self.choix_5,
                    self.choix_6,
                ],
                start=1,
            )
            if texte
        ]


class ReponseQuestionDuJour(models.Model):
    question = models.ForeignKey(
        QuestionDuJour,
        on_delete=models.CASCADE,
        related_name="reponses",
    )
    choix = models.PositiveSmallIntegerField()
    session = models.CharField(max_length=40, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]
        verbose_name = "Reponse a la question du jour"
        verbose_name_plural = "Reponses aux questions du jour"
        constraints = [
            models.UniqueConstraint(
                fields=["question", "session"],
                name="une_reponse_par_session_et_question",
            )
        ]

    def __str__(self):
        return f"{self.question.date_affichage} - choix {self.choix}"

    @property
    def choix_texte(self):
        return dict(self.question.choix_disponibles()).get(
            self.choix,
            "Choix retire",
        )


class EchantillonCouleur(models.Model):
    STATUT_PREPARATION = "preparation"
    STATUT_APPROUVER = "a_approuver"
    STATUT_APPROUVE = "approuve"
    STATUT_REFUSE = "refuse"
    STATUT_CHOICES = [
        (STATUT_PREPARATION, "En preparation"),
        (STATUT_APPROUVER, "A approuver"),
        (STATUT_APPROUVE, "Approuve"),
        (STATUT_REFUSE, "Refuse"),
    ]
    SUBSTRAT_CHOICES = [
        ("papier_couche", "Papier couche"),
        ("papier_non_couche", "Papier non couche"),
        ("carton", "Carton"),
        ("film", "Film"),
        ("foil", "Foil"),
        ("plastique", "Plastique"),
        ("autre", "Autre"),
    ]

    nom_client = models.CharField(max_length=160)
    projet = models.CharField(max_length=180)
    couleur = models.CharField(max_length=120)
    reference = models.CharField(
        max_length=120,
        blank=True,
        help_text="Exemple: Pantone 485 C, CMYK, HEX ou reference client.",
    )
    substrat = models.CharField(
        max_length=30,
        choices=SUBSTRAT_CHOICES,
        default="papier_couche",
    )
    surface = models.CharField(
        max_length=120,
        blank=True,
        help_text="Exemple: brillant, mat, metallise, transparent.",
    )
    blanc_soutien = models.BooleanField(default=False)
    couches_blanc = models.PositiveSmallIntegerField(default=0)
    opacite_blanc = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Pourcentage optionnel, exemple: 85.00.",
    )
    hex_couleur = models.CharField(
        max_length=7,
        blank=True,
        help_text="Exemple: #D81818 pour afficher un apercu.",
    )
    cible_l = models.DecimalField(max_digits=6, decimal_places=2)
    cible_a = models.DecimalField(max_digits=6, decimal_places=2)
    cible_b = models.DecimalField(max_digits=6, decimal_places=2)
    mesure_l = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    mesure_a = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    mesure_b = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    tolerance_delta_e = models.DecimalField(max_digits=5, decimal_places=2, default=2.00)
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default=STATUT_PREPARATION,
    )
    commentaire = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date_modification"]
        verbose_name = "Echantillon couleur"
        verbose_name_plural = "Echantillons couleur"

    def __str__(self):
        return f"{self.nom_client} - {self.couleur}"

    @property
    def delta_e(self):
        mesure = self.mesures.order_by("ordre", "id").first()
        if mesure:
            return mesure.delta_e
        return self._calculate_delta_e(self.mesure_l, self.mesure_a, self.mesure_b)

    @property
    def resultat(self):
        if not self.delta_e_values:
            return "En attente de mesure"
        if self.pire_delta_e <= float(self.tolerance_delta_e):
            return "Accepte"
        return "Refuse"

    @property
    def delta_e_values(self):
        values = [mesure.delta_e for mesure in self.mesures.all() if mesure.delta_e is not None]
        if values:
            return values
        delta_e = self._calculate_delta_e(self.mesure_l, self.mesure_a, self.mesure_b)
        return [delta_e] if delta_e is not None else []

    @property
    def moyenne_delta_e(self):
        values = self.delta_e_values
        if not values:
            return None
        return round(sum(values) / len(values), 2)

    @property
    def meilleur_delta_e(self):
        values = self.delta_e_values
        if not values:
            return None
        return round(min(values), 2)

    @property
    def pire_delta_e(self):
        values = self.delta_e_values
        if not values:
            return None
        return round(max(values), 2)

    @property
    def apercu_hex(self):
        if self.hex_couleur:
            return self.hex_couleur
        if self.cible_l is None or self.cible_a is None or self.cible_b is None:
            return None
        return self._lab_to_srgb_hex(self.cible_l, self.cible_a, self.cible_b)

    def _calculate_delta_e(self, mesure_l, mesure_a, mesure_b):
        if mesure_l is None or mesure_a is None or mesure_b is None:
            return None

        delta_l = float(self.cible_l) - float(mesure_l)
        delta_a = float(self.cible_a) - float(mesure_a)
        delta_b = float(self.cible_b) - float(mesure_b)
        return round(math.sqrt(delta_l**2 + delta_a**2 + delta_b**2), 2)

    def _lab_to_srgb_hex(self, lab_l, lab_a, lab_b):
        l_value = float(lab_l)
        a_value = float(lab_a)
        b_value = float(lab_b)

        y = (l_value + 16) / 116
        x = a_value / 500 + y
        z = y - b_value / 200

        def lab_to_xyz_channel(value):
            if value**3 > 0.008856:
                return value**3
            return (value - 16 / 116) / 7.787

        x = 95.047 * lab_to_xyz_channel(x)
        y = 100.000 * lab_to_xyz_channel(y)
        z = 108.883 * lab_to_xyz_channel(z)

        x /= 100
        y /= 100
        z /= 100

        red = x * 3.2406 + y * -1.5372 + z * -0.4986
        green = x * -0.9689 + y * 1.8758 + z * 0.0415
        blue = x * 0.0557 + y * -0.2040 + z * 1.0570

        def srgb_channel(value):
            if value > 0.0031308:
                value = 1.055 * (value ** (1 / 2.4)) - 0.055
            else:
                value *= 12.92
            value = max(0, min(1, value))
            return round(value * 255)

        return "#{:02X}{:02X}{:02X}".format(
            srgb_channel(red),
            srgb_channel(green),
            srgb_channel(blue),
        )


class LectureCouleur(models.Model):
    echantillon = models.ForeignKey(
        EchantillonCouleur,
        on_delete=models.CASCADE,
        related_name="mesures",
    )
    nom = models.CharField(max_length=80, blank=True)
    mesure_l = models.DecimalField(max_digits=6, decimal_places=2)
    mesure_a = models.DecimalField(max_digits=6, decimal_places=2)
    mesure_b = models.DecimalField(max_digits=6, decimal_places=2)
    ordre = models.PositiveIntegerField(default=0)
    commentaire = models.CharField(max_length=180, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["ordre", "id"]
        verbose_name = "Lecture couleur"
        verbose_name_plural = "Lectures couleur"

    def __str__(self):
        return self.nom or f"Lecture {self.ordre}"

    @property
    def delta_e(self):
        return self.echantillon._calculate_delta_e(
            self.mesure_l,
            self.mesure_a,
            self.mesure_b,
        )

    @property
    def resultat(self):
        if self.delta_e <= float(self.echantillon.tolerance_delta_e):
            return "Pass"
        return "Fail"


class CorrectionFormule(models.Model):
    echantillon = models.ForeignKey(
        EchantillonCouleur,
        on_delete=models.CASCADE,
        related_name="corrections",
    )
    titre = models.CharField(max_length=120, default="Correction")
    poids_batch = models.DecimalField(max_digits=8, decimal_places=2, default=1000.00)
    pro_blue_ajout = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    green_ajout = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    trans_white_reduction = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    autre_correction = models.CharField(max_length=180, blank=True)
    mesure_apres_l = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    mesure_apres_a = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    mesure_apres_b = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    commentaire = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]
        verbose_name = "Correction formule"
        verbose_name_plural = "Corrections formule"

    def __str__(self):
        return f"{self.echantillon} - {self.titre}"

    @property
    def delta_e_apres(self):
        return self.echantillon._calculate_delta_e(
            self.mesure_apres_l,
            self.mesure_apres_a,
            self.mesure_apres_b,
        )

    @property
    def resultat_apres(self):
        delta_e = self.delta_e_apres
        if delta_e is None:
            return "En attente"
        if delta_e <= float(self.echantillon.tolerance_delta_e):
            return "Pass"
        return "Fail"


class DemandeDevis(models.Model):
    class Produit(models.TextChoices):
        CARTES = "cartes", "Cartes d'affaires"
        REMERCIEMENT = "merci", "Cartes de remerciement"
        DEPLIANTS = "depliants", "D\u00e9pliants et prospectus"
        AFFICHES = "affiches", "Affiches"
        ETIQUETTES = "etiquettes", "\u00c9tiquettes et autocollants"
        MARIAGE = "mariage", "Papeterie de mariage"
        CHANDAILS = "chandails", "Chandails personnalis\u00e9s"
        BOUGIES = "bougies", "Bougies personnalis\u00e9es"
        SACS = "sacs", "Sacs personnalis\u00e9s"
        ECHANTILLONS = "echantillons", "\u00c9chantillons et conseils couleur"
        INSTRUMENT = "instrument", "Instrument de mesure de la couleur"
        FORMATION = "formation", "Formation en atelier"
        INSTRU_FORM = "instru_form", "Instrument de mesure et formation en atelier"
        SUR_MESURE = "sur_mesure", "Impression sur mesure"

    nom = models.CharField(max_length=120)
    courriel = models.EmailField()
    produit = models.CharField(max_length=12, choices=Produit.choices)
    modele = models.CharField(max_length=80, blank=True)
    reference_panier = models.UUIDField(null=True, blank=True, editable=False, db_index=True)
    quantite = models.PositiveIntegerField()
    date_souhaitee = models.DateField(blank=True, null=True)
    description = models.TextField(max_length=2000, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]
        verbose_name = "demande de devis"
        verbose_name_plural = "demandes de devis"

    def __str__(self):
        return f"{self.nom} : {self.get_produit_display()}"


class OffreNBOS(models.Model):
    modele = models.SlugField(max_length=80)
    titre = models.CharField(max_length=140)
    photo = models.FileField(
        upload_to="nbos/photos/",
        blank=True,
        validators=[image_file_validator, validate_image_file],
    )
    prix_regulier = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True)
    prix_offre = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True)
    coupon = models.CharField(max_length=40, blank=True)
    conditions = models.CharField(max_length=250)
    expiration = models.DateField()
    publiee = models.BooleanField(default=False)

    class Meta:
        verbose_name = "offre NBOS"
        verbose_name_plural = "offres NBOS"
        ordering = ["-pk"]

    def __str__(self):
        return self.titre


class AlerteNBOS(models.Model):
    courriel = models.EmailField()
    modele = models.SlugField(max_length=80)
    offres_envoyees = models.ManyToManyField(OffreNBOS, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["courriel", "modele"], name="nbos_courriel_modele"),
        ]


class Commentaire(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="commentaires",
    )
    nom = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    message = models.TextField()
    reponse = models.TextField(blank=True)
    approuve = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_reponse = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-date_creation"]

    def __str__(self):
        return f"Commentaire de {self.nom} sur {self.article}"

    def save(self, *args, **kwargs):
        if self.reponse and not self.date_reponse:
            self.date_reponse = timezone.now()
        super().save(*args, **kwargs)
