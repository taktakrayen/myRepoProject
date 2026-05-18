from django.forms import ModelForm
from django import forms
from .models import Produit, Fournisseur
from django.contrib.auth.models import User

class ProduitForm(ModelForm):
    class Meta:
        model = Produit
        fields = "__all__"

class LoginForm(forms.Form):
    username = forms.CharField(label="Nom d'utilisateur", max_length=100)
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)

class FiltreVitrine(forms.Form):
    """Formulaire pour filtrer les produits dans la vitrine"""
    prix_min = forms.DecimalField(
        label="Prix minimum",
        required=False,
        min_value=0,
        decimal_places=3,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.000'})
    )
    prix_max = forms.DecimalField(
        label="Prix maximum",
        required=False,
        min_value=0,
        decimal_places=3,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Max'})
    )
    en_stock = forms.BooleanField(
        label="En stock uniquement",
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

class ModifierProfilForm(forms.ModelForm):
    """Formulaire pour modifier le profil utilisateur"""
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'email': 'Email',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }