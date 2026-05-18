from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

GROUPE_CHOICES = [
    ('A+','A+'),('A-','A-'),('B+','B+'),('B-','B-'),
    ('AB+','AB+'),('AB-','AB-'),('O+','O+'),('O-','O-'),
]

# Tableau de compatibilité sanguine (receveur: donneurs compatibles)
COMPATIBILITE = {
    'A+':  ['A+','A-','O+','O-'],
    'A-':  ['A-','O-'],
    'B+':  ['B+','B-','O+','O-'],
    'B-':  ['B-','O-'],
    'AB+': ['A+','A-','B+','B-','AB+','AB-','O+','O-'],
    'AB-': ['A-','B-','AB-','O-'],
    'O+':  ['O+','O-'],
    'O-':  ['O-'],
}


class Donneur(models.Model):
    SEXE_CHOICES = [('M','Masculin'),('F','Féminin')]

    user           = models.OneToOneField(User, on_delete=models.CASCADE, related_name='donneur')
    groupe_sanguin = models.CharField(max_length=3, choices=GROUPE_CHOICES)
    sexe           = models.CharField(max_length=1, choices=SEXE_CHOICES)
    date_naissance = models.DateField()
    ville          = models.CharField(max_length=100)
    telephone      = models.CharField(max_length=20, blank=True)
    actif          = models.BooleanField(default=True, help_text='Décocher pour indisponibilité temporaire')

    class Meta:
        verbose_name = 'Donneur'
        verbose_name_plural = 'Donneurs'
        ordering = ['user__last_name']

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.groupe_sanguin})"

    def delai_jours(self):
        return 56 if self.sexe == 'M' else 84

    def dernier_don(self):
        return Don.objects.filter(donneur=self.user, valide=True).order_by('-date_don').first()

    def prochaine_date_eligibilite(self):
        dernier = self.dernier_don()
        if dernier:
            return dernier.date_don + timedelta(days=self.delai_jours())
        return None

    def est_eligible(self):
        if not self.actif:
            return False
        prochaine = self.prochaine_date_eligibilite()
        if prochaine is None:
            return True
        return timezone.now().date() >= prochaine


class Hopital(models.Model):
    user      = models.OneToOneField(User, on_delete=models.CASCADE, related_name='hopital')
    nom       = models.CharField(max_length=200)
    adresse   = models.CharField(max_length=255)
    ville     = models.CharField(max_length=100)
    agrement  = models.CharField(max_length=100, unique=True, help_text="Numéro d'agrément officiel")
    telephone = models.CharField(max_length=20, blank=True)
    email     = models.EmailField(blank=True)
    valide    = models.BooleanField(default=False, help_text="Validé par l'administrateur")
    date_inscription = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Hôpital'
        verbose_name_plural = 'Hôpitaux'
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} — {self.ville}"


class DemandeUrgente(models.Model):
    STATUT_CHOICES = [('active','Active'),('cloturee','Clôturée')]

    hopital        = models.ForeignKey(Hopital, on_delete=models.CASCADE, related_name='demandes')
    groupe_sanguin = models.CharField(max_length=3, choices=GROUPE_CHOICES)
    quantite       = models.PositiveIntegerField(help_text='Nombre de poches')
    delai          = models.DateField(help_text='Date limite')
    description    = models.TextField(blank=True)
    statut         = models.CharField(max_length=10, choices=STATUT_CHOICES, default='active')
    date_publication = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Demande urgente'
        verbose_name_plural = 'Demandes urgentes'
        ordering = ['-date_publication']

    def __str__(self):
        return f"{self.groupe_sanguin} — {self.hopital.nom} ({self.statut})"

    def nb_reponses(self):
        return self.reponses.filter(statut='confirme').count()


class Don(models.Model):
    donneur  = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dons')
    hopital  = models.ForeignKey(Hopital, on_delete=models.SET_NULL, null=True, blank=True, related_name='dons_recus')
    date_don = models.DateField()
    notes    = models.TextField(blank=True)
    valide   = models.BooleanField(default=True)
    # Confirmation par l'hôpital
    confirme_hopital = models.BooleanField(default=False, help_text='Confirmé par l\'hôpital')
    date_confirmation = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Don'
        verbose_name_plural = 'Dons'
        ordering = ['-date_don']

    def __str__(self):
        return f"{self.donneur.username} — {self.date_don}"


class Campagne(models.Model):
    hopital        = models.ForeignKey(Hopital, on_delete=models.CASCADE, related_name='campagnes')
    nom            = models.CharField(max_length=200)
    date           = models.DateField(help_text='Date de début de la campagne')
    date_fin       = models.DateField(null=True, blank=True, help_text='Date d\'expiration de la campagne')
    lieu           = models.CharField(max_length=255)
    groupes_cibles = models.CharField(max_length=100, help_text='Ex: A+, O-, B+ ou Tous')
    capacite_totale = models.PositiveIntegerField(help_text='Nombre total de créneaux')
    description    = models.TextField(blank=True)
    date_publication = models.DateTimeField(auto_now_add=True, help_text='Date de publication')

    class Meta:
        verbose_name = 'Campagne'
        verbose_name_plural = 'Campagnes'
        ordering = ['date']

    def __str__(self):
        return f"{self.nom} — {self.date}"

    def places_restantes(self):
        return max(0, self.capacite_totale - self.inscriptions.count())

    def est_complete(self):
        return self.places_restantes() <= 0

    def est_expiree(self):
        """Vérifie si la campagne est expirée"""
        today = timezone.now().date()
        if self.date_fin:
            return today > self.date_fin
        return today > self.date

    def est_active(self):
        """Vérifie si la campagne est active (non expirée et pas complète)"""
        return not self.est_expiree() and not self.est_complete()


class Inscription(models.Model):
    campagne       = models.ForeignKey(Campagne, on_delete=models.CASCADE, related_name='inscriptions')
    donneur        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inscriptions_campagnes')
    creneau_horaire = models.TimeField(help_text='Heure souhaitée')
    date_inscription = models.DateTimeField(auto_now_add=True)
    present        = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Inscription campagne'
        verbose_name_plural = 'Inscriptions campagnes'
        unique_together = ('campagne', 'donneur')

    def __str__(self):
        return f"{self.donneur.username} → {self.campagne.nom}"


class ReponseAppel(models.Model):
    STATUT_CHOICES = [
        ('en_attente','En attente'),
        ('confirme','Confirmé'),
        ('annule','Annulé'),
    ]
    demande      = models.ForeignKey(DemandeUrgente, on_delete=models.CASCADE, related_name='reponses')
    donneur      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reponses_appels')
    date_reponse = models.DateTimeField(auto_now_add=True)
    statut       = models.CharField(max_length=12, choices=STATUT_CHOICES, default='en_attente')

    class Meta:
        verbose_name = 'Réponse appel'
        verbose_name_plural = 'Réponses aux appels'
        unique_together = ('demande', 'donneur')

    def __str__(self):
        return f"{self.donneur.username} → {self.demande}"
