from django import forms
from django.contrib.auth.models import User
from .models import Donneur, Hopital, DemandeUrgente, Don, Campagne, Inscription, GROUPE_CHOICES


def fc(placeholder='', cls='form-control'):
    return {'class': cls, 'placeholder': placeholder}


# ── Auth ──────────────────────────────────────────────────────────────────────

class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs=fc("Nom d'utilisateur")))
    password = forms.CharField(widget=forms.PasswordInput(attrs=fc('Mot de passe')))


class InscriptionDonneurForm(forms.Form):
    username       = forms.CharField(widget=forms.TextInput(attrs=fc("Nom d'utilisateur *")))
    first_name     = forms.CharField(label='Prénom', widget=forms.TextInput(attrs=fc('Prénom *')))
    last_name      = forms.CharField(label='Nom', widget=forms.TextInput(attrs=fc('Nom *')))
    email          = forms.EmailField(required=False, widget=forms.EmailInput(attrs=fc('Email')))
    password1      = forms.CharField(label='Mot de passe', widget=forms.PasswordInput(attrs=fc('Mot de passe *')))
    password2      = forms.CharField(label='Confirmer', widget=forms.PasswordInput(attrs=fc('Confirmer le mot de passe *')))
    groupe_sanguin = forms.ChoiceField(choices=GROUPE_CHOICES, widget=forms.Select(attrs={'class':'form-select'}))
    SEXE           = [('M','Masculin'),('F','Féminin')]
    sexe           = forms.ChoiceField(choices=SEXE, widget=forms.Select(attrs={'class':'form-select'}))
    date_naissance = forms.DateField(widget=forms.DateInput(attrs={'class':'form-control','type':'date'}))
    ville          = forms.CharField(widget=forms.TextInput(attrs=fc('Votre ville *')))
    telephone      = forms.CharField(required=False, widget=forms.TextInput(attrs=fc('Téléphone')))

    def clean(self):
        d = super().clean()
        if d.get('password1') != d.get('password2'):
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        if d.get('password1') and len(d['password1']) < 6:
            raise forms.ValidationError("Mot de passe trop court (6 caractères minimum).")
        if d.get('username') and User.objects.filter(username=d['username']).exists():
            raise forms.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return d


class InscriptionHopitalForm(forms.Form):
    username   = forms.CharField(widget=forms.TextInput(attrs=fc("Nom d'utilisateur *")))
    email      = forms.EmailField(required=False, widget=forms.EmailInput(attrs=fc('Email')))
    password1  = forms.CharField(label='Mot de passe', widget=forms.PasswordInput(attrs=fc('Mot de passe *')))
    password2  = forms.CharField(label='Confirmer', widget=forms.PasswordInput(attrs=fc('Confirmer *')))
    nom        = forms.CharField(widget=forms.TextInput(attrs=fc("Nom de l'hôpital *")))
    adresse    = forms.CharField(widget=forms.TextInput(attrs=fc('Adresse complète *')))
    ville      = forms.CharField(widget=forms.TextInput(attrs=fc('Ville *')))
    agrement   = forms.CharField(widget=forms.TextInput(attrs=fc("Numéro d'agrément *")))
    telephone  = forms.CharField(required=False, widget=forms.TextInput(attrs=fc('Téléphone')))

    def clean(self):
        d = super().clean()
        if d.get('password1') != d.get('password2'):
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        if d.get('username') and User.objects.filter(username=d['username']).exists():
            raise forms.ValidationError("Ce nom d'utilisateur est déjà pris.")
        if d.get('agrement') and Hopital.objects.filter(agrement=d['agrement']).exists():
            raise forms.ValidationError("Ce numéro d'agrément est déjà enregistré.")
        return d


# ── Profil ────────────────────────────────────────────────────────────────────

class ProfilUserForm(forms.ModelForm):
    """Modification infos compte (prénom, nom, email)"""
    class Meta:
        model  = User
        fields = ['first_name','last_name','email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class':'form-control'}),
            'last_name':  forms.TextInput(attrs={'class':'form-control'}),
            'email':      forms.EmailInput(attrs={'class':'form-control'}),
        }


class ProfilDonneurForm(forms.ModelForm):
    class Meta:
        model  = Donneur
        fields = ['groupe_sanguin','sexe','date_naissance','ville','telephone','actif']
        widgets = {
            'groupe_sanguin': forms.Select(attrs={'class':'form-select'}),
            'sexe':           forms.Select(attrs={'class':'form-select'}),
            'date_naissance': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'ville':          forms.TextInput(attrs={'class':'form-control'}),
            'telephone':      forms.TextInput(attrs={'class':'form-control'}),
        }


class ProfilHopitalForm(forms.ModelForm):
    class Meta:
        model  = Hopital
        fields = ['nom','adresse','ville','telephone','email']
        widgets = {
            'nom':       forms.TextInput(attrs={'class':'form-control'}),
            'adresse':   forms.TextInput(attrs={'class':'form-control'}),
            'ville':     forms.TextInput(attrs={'class':'form-control'}),
            'telephone': forms.TextInput(attrs={'class':'form-control'}),
            'email':     forms.EmailInput(attrs={'class':'form-control'}),
        }


# ── Don ───────────────────────────────────────────────────────────────────────

class DonForm(forms.ModelForm):
    class Meta:
        model  = Don
        fields = ['hopital','date_don','notes']
        widgets = {
            'hopital':  forms.Select(attrs={'class':'form-select'}),
            'date_don': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'notes':    forms.Textarea(attrs={'class':'form-control','rows':3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['hopital'].queryset = Hopital.objects.filter(valide=True)
        self.fields['hopital'].empty_label = '-- Choisir un hôpital --'


# ── Hôpital ───────────────────────────────────────────────────────────────────

class DemandeUrgenteForm(forms.ModelForm):
    class Meta:
        model  = DemandeUrgente
        fields = ['groupe_sanguin','quantite','delai','description']
        widgets = {
            'groupe_sanguin': forms.Select(attrs={'class':'form-select'}),
            'quantite':       forms.NumberInput(attrs={'class':'form-control','min':1}),
            'delai':          forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'description':    forms.Textarea(attrs={'class':'form-control','rows':3}),
        }


class CampagneForm(forms.ModelForm):
    class Meta:
        model  = Campagne
        fields = ['nom','date','date_fin','lieu','groupes_cibles','capacite_totale','description']
        widgets = {
            'nom':             forms.TextInput(attrs={'class':'form-control'}),
            'date':            forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'date_fin':        forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'lieu':            forms.TextInput(attrs={'class':'form-control'}),
            'groupes_cibles':  forms.TextInput(attrs={'class':'form-control','placeholder':'Ex: A+, O-, B+ ou Tous'}),
            'capacite_totale': forms.NumberInput(attrs={'class':'form-control','min':1}),
            'description':     forms.Textarea(attrs={'class':'form-control','rows':3}),
        }

    def clean(self):
        from django.utils import timezone
        d = super().clean()
        today = timezone.now().date()
        
        # Vérifier que la date de début n'est pas dans le passé
        if d.get('date') and d['date'] < today:
            raise forms.ValidationError("La date de début ne peut pas être dans le passé.")
        
        # Vérifier que la date d'expiration n'est pas dans le passé
        if d.get('date_fin') and d['date_fin'] < today:
            raise forms.ValidationError("La date d'expiration ne peut pas être dans le passé. La campagne aurait déjà expiré.")
        
        # Vérifier que date_fin >= date si date_fin est définie
        if d.get('date') and d.get('date_fin') and d['date_fin'] < d['date']:
            raise forms.ValidationError("La date d'expiration doit être après ou égale à la date de début.")
        
        return d


class InscriptionCampagneForm(forms.ModelForm):
    class Meta:
        model  = Inscription
        fields = ['creneau_horaire']
        widgets = {
            'creneau_horaire': forms.TimeInput(attrs={'class':'form-control','type':'time'}),
        }


# ── Recherche ─────────────────────────────────────────────────────────────────

class RechercheDemandeForm(forms.Form):
    groupe_sanguin = forms.ChoiceField(
        choices=[('','Tous les groupes')]+list(GROUPE_CHOICES),
        required=False,
        widget=forms.Select(attrs={'class':'form-select'})
    )
    ville = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Ville...'})
    )
