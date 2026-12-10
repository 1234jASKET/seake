# Alertes NB

NB publie les offres saisies dans l'admin SEAKE. Il ne surveille pas les prix
de boutiques externes et ne modifie pas le panier ou les devis.

1. Dans l'admin, ajoutez une offre NBOS pour un produit. Indiquez ses conditions,
   sa date limite et un coupon ou une baisse de prix. Cochez la publication.
2. En production, configurez un expéditeur vérifié et les réglages SMTP
   (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`,
   `DEFAULT_FROM_EMAIL`). Définissez `NBOS_BASE_URL` sur le site public,
   `NBOS_SENDER_NAME` au nom de l'entreprise et `NBOS_MAILING_ADDRESS` à
   son adresse postale d'affaires, puis activez les inscriptions avec
   `NBOS_ALERTS_ENABLED=1`.
3. Après un essai de bout en bout, exécutez périodiquement
   `python manage.py envoyer_alertes_nbos` depuis une seule tâche planifiée
   reliée à la même base que le site. Ne pas superposer les exécutions.
   Créez une nouvelle offre pour notifier une nouvelle promotion.

### Tâche Render

- Dépôt et branche : ceux du service Web, branche `main`.
- Build : `pip install -r requirements.txt`.
- Horaire : `*/30 * * * *` (UTC, toutes les 30 minutes).
- Commande : `python manage.py envoyer_alertes_nbos`.
- Utilisez la base PostgreSQL de SEAKE et partagez les réglages de courriel
  et NB ci-dessus. Donnez à la tâche la même `SECRET_KEY` que le service Web
  pour que les liens signés de désinscription fonctionnent. Définissez
  `DEBUG=False` et ajoutez les valeurs secrètes dans Render, pas dans Git.

Les alertes NB sont distinctes des abonnements à l'infolettre. Une
confirmation par courriel est nécessaire et chaque alerte inclut un lien de
désinscription. Ne publiez pas avant d'avoir vérifié le parcours et les
coordonnées de l'expéditeur.
