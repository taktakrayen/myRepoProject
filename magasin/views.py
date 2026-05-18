from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Produit, Category, Commande, LigneCommande, Adresse
from .forms import ProduitForm, LoginForm, FiltreVitrine, ModifierProfilForm


def context_panier(request):
    nb = 0
    if request.user.is_authenticated:
        cmd = Commande.objects.filter(utilisateur=request.user, statut='panier').first()
        if cmd:
            nb = cmd.lignecommande_set.count()
    return nb


def accueil(request):
    """Page d'accueil principale — affiche les deux applications."""
    return render(request, 'magasin/acceuil.html')


def vitrine(request):
    produits = Produit.objects.select_related('category').all()
    recherche = request.GET.get('q', '').strip()
    if recherche:
        produits = produits.filter(libelle__icontains=recherche)
    nb_panier = context_panier(request)
    return render(request, 'magasin/vitrine.html', {
        'produits': produits, 'nb_panier': nb_panier, 'recherche': recherche,
    })


def login_view(request):
    form = LoginForm()
    error = None
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user:
                login(request, user)
                return redirect(request.GET.get('next', 'vitrine'))
            error = "Identifiants incorrects."
    return render(request, 'magasin/login.html', {'form': form, 'error': error})


def logout_view(request):
    logout(request)
    return redirect('accueil')


def register_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        email = request.POST.get('email', '')
        if not username:
            error = "Nom d'utilisateur requis."
        elif password1 != password2:
            error = "Les mots de passe ne correspondent pas."
        elif len(password1) < 6:
            error = "Mot de passe trop court (6 caractères minimum)."
        elif User.objects.filter(username=username).exists():
            error = "Ce nom d'utilisateur est déjà pris."
        else:
            user = User.objects.create_user(username=username, email=email, password=password1)
            login(request, user)
            messages.success(request, f"Bienvenue {username} !")
            return redirect('vitrine')
    return render(request, 'magasin/register.html', {'error': error})


@login_required(login_url='/magasin/login/')
def panier(request):
    commande, _ = Commande.objects.get_or_create(utilisateur=request.user, statut='panier')
    lignes = commande.lignecommande_set.select_related('produit').all()
    nb_panier = lignes.count()
    return render(request, 'magasin/panier.html', {
        'commande': commande, 'lignes': lignes, 'nb_panier': nb_panier,
    })


@login_required(login_url='/magasin/login/')
def ajouter_panier(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id)
    commande, _ = Commande.objects.get_or_create(utilisateur=request.user, statut='panier')
    ligne, created = LigneCommande.objects.get_or_create(commande=commande, produit=produit)
    if not created:
        ligne.quantite += 1
        ligne.save()
    messages.success(request, f'"{produit.libelle}" ajouté au panier.')
    return redirect('vitrine')


@login_required(login_url='/magasin/login/')
def supprimer_ligne(request, ligne_id):
    ligne = get_object_or_404(LigneCommande, id=ligne_id, commande__utilisateur=request.user)
    ligne.delete()
    messages.info(request, 'Produit retiré du panier.')
    return redirect('panier')


@login_required(login_url='/magasin/login/')
def mes_adresses(request):
    adresses = Adresse.objects.filter(utilisateur=request.user)
    nb_panier = context_panier(request)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            Adresse.objects.create(
                utilisateur=request.user,
                nom_complet=request.POST.get('nom_complet', ''),
                telephone=request.POST.get('telephone', ''),
                adresse=request.POST.get('adresse', ''),
                ville=request.POST.get('ville', ''),
                code_postal=request.POST.get('code_postal', ''),
                par_defaut=request.POST.get('par_defaut') == 'on',
            )
            messages.success(request, 'Adresse ajoutée.')
            return redirect('mes_adresses')
        elif action == 'supprimer':
            adr = get_object_or_404(Adresse, id=request.POST.get('adresse_id'), utilisateur=request.user)
            adr.delete()
            messages.info(request, 'Adresse supprimée.')
            return redirect('mes_adresses')
    return render(request, 'magasin/mes_adresses.html', {'adresses': adresses, 'nb_panier': nb_panier})


@login_required(login_url='/magasin/login/')
def checkout_livraison(request):
    commande, _ = Commande.objects.get_or_create(utilisateur=request.user, statut='panier')
    adresses = Adresse.objects.filter(utilisateur=request.user)
    nb_panier = context_panier(request)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'choisir':
            adr = get_object_or_404(Adresse, id=request.POST.get('adresse_id'), utilisateur=request.user)
            commande.adresse_livraison = adr
            commande.statut = 'en_attente'
            commande.save()
            return redirect('checkout_paiement')
        elif action == 'nouvelle':
            sauvegarder = request.POST.get('sauvegarder') == 'on'
            adr = Adresse.objects.create(
                utilisateur=request.user,
                nom_complet=request.POST.get('nom_complet', ''),
                telephone=request.POST.get('telephone', ''),
                adresse=request.POST.get('adresse', ''),
                ville=request.POST.get('ville', ''),
                code_postal=request.POST.get('code_postal', ''),
                par_defaut=False,
            )
            if not sauvegarder:
                pass  # keep it anyway for the order reference
            commande.adresse_livraison = adr
            commande.statut = 'en_attente'
            commande.save()
            return redirect('checkout_paiement')
    return render(request, 'magasin/checkout_livraison.html', {
        'commande': commande, 'adresses': adresses, 'nb_panier': nb_panier,
    })


@login_required(login_url='/magasin/login/')
def checkout_paiement(request):
    commande = get_object_or_404(Commande, utilisateur=request.user, statut='en_attente')
    nb_panier = context_panier(request)
    error = None
    if request.method == 'POST':
        mode = request.POST.get('mode_paiement')
        if not mode:
            error = "Veuillez choisir un mode de paiement."
        else:
            import random, string
            commande.mode_paiement = mode
            commande.statut = 'payee'
            commande.paiement_confirme = True
            commande.numero_suivi = 'SV' + ''.join(random.choices(string.digits, k=8))
            commande.save()
            return redirect('confirmation')
    return render(request, 'magasin/checkout_paiement.html', {
        'commande': commande, 'error': error, 'nb_panier': nb_panier,
    })


@login_required(login_url='/magasin/login/')
def confirmation(request):
    commande = Commande.objects.filter(utilisateur=request.user, statut='payee').order_by('-dateCde').first()
    nb_panier = context_panier(request)
    return render(request, 'magasin/confirmation.html', {'commande': commande, 'nb_panier': nb_panier})


# ========== NOUVELLES FONCTIONNALITÉS ==========

def vitrine_filtree(request):
    """Affiche la vitrine avec filtres par prix et stock"""
    produits = Produit.objects.select_related('category').all()
    categories = Category.objects.all()
    cat_id = request.GET.get('categorie')
    prix_min = request.GET.get('prix_min')
    prix_max = request.GET.get('prix_max')
    en_stock = request.GET.get('en_stock')
    
    if cat_id:
        produits = produits.filter(category_id=cat_id)
    
    if prix_min:
        try:
            produits = produits.filter(prix__gte=float(prix_min))
        except ValueError:
            pass
    
    if prix_max:
        try:
            produits = produits.filter(prix__lte=float(prix_max))
        except ValueError:
            pass
    
    if en_stock == 'on' or en_stock == 'true':
        produits = produits.filter(quantite_stock__gt=0)
    
    nb_panier = context_panier(request)
    form = FiltreVitrine(request.GET)
    
    return render(request, 'magasin/vitrine.html', {
        'produits': produits, 'categories': categories,
        'cat_id': cat_id, 'nb_panier': nb_panier, 'form': form,
        'prix_min': prix_min, 'prix_max': prix_max, 'en_stock': en_stock
    })


def login_livreur(request):
    """Login pour les livreurs"""
    form = LoginForm()
    error = None
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user and user.groups.filter(name='livreur').exists():
                login(request, user)
                return redirect(request.GET.get('next', 'dashboard_livreur'))
            elif user:
                error = "Vous n'êtes pas autorisé. Vous devez être livreur."
                user = None
            else:
                error = "Identifiants incorrects."
    return render(request, 'magasin/login_livreur.html', {'form': form, 'error': error})


@user_passes_test(lambda u: u.groups.filter(name='livreur').exists(), login_url='/magasin/login_livreur/')
def dashboard_livreur(request):
    """Dashboard pour que le livreur voie et modifie l'état des livraisons"""
    # Afficher les commandes payées et en cours de livraison assignées à ce livreur ou non assignées
    commandes = Commande.objects.filter(
        statut__in=['payee', 'en_livraison', 'livree']
    ).select_related('utilisateur', 'adresse_livraison').order_by('-dateCde')
    
    # Filtrer par livreur si assigné, ou afficher toutes les commandes prêtes pour livraison
    commandes_assignees = commandes.filter(livreur=request.user)
    commandes_disponibles = commandes.filter(livreur__isnull=True, statut__in=['payee', 'en_livraison'])
    
    if request.method == 'POST':
        action = request.POST.get('action')
        cmd_id = request.POST.get('commande_id')
        
        if action == 'assigner':
            cmd = get_object_or_404(Commande, id=cmd_id)
            if cmd.livreur is None:
                cmd.livreur = request.user
                cmd.statut = 'en_livraison'
                cmd.save()
                messages.success(request, f'Commande {cmd.id} assignée et marquée comme "En cours de livraison".')
        
        elif action == 'marquer_livree':
            cmd = get_object_or_404(Commande, id=cmd_id, livreur=request.user)
            cmd.statut = 'livree'
            cmd.save()
            messages.success(request, f'Commande {cmd.id} marquée comme livrée.')
        
        return redirect('dashboard_livreur')
    
    return render(request, 'magasin/dashboard_livreur.html', {
        'commandes_assignees': commandes_assignees,
        'commandes_disponibles': commandes_disponibles,
    })


@login_required(login_url='/magasin/login/')
def mes_commandes(request):
    """Affiche toutes les commandes de l'utilisateur"""
    commandes = Commande.objects.filter(utilisateur=request.user).exclude(statut='panier').order_by('-dateCde')
    nb_panier = context_panier(request)
    
    return render(request, 'magasin/mes_commandes.html', {
        'commandes': commandes,
        'nb_panier': nb_panier,
    })


@login_required(login_url='/magasin/login/')
def modifier_profil(request):
    """Permet à l'utilisateur de modifier son profil"""
    nb_panier = context_panier(request)
    
    if request.method == 'POST':
        form = ModifierProfilForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Votre profil a été modifié avec succès.')
            return redirect('modifier_profil')
    else:
        form = ModifierProfilForm(instance=request.user)
    
    return render(request, 'magasin/modifier_profil.html', {
        'form': form,
        'nb_panier': nb_panier,
    })


from rest_framework import viewsets
from rest_framework.response import Response
from .serializers import CategorieSerializer, ProduitSerializer


class CategorieViewset(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorieSerializer


class ProduitViewset(viewsets.ModelViewSet):
    serializer_class = ProduitSerializer

    def get_queryset(self):
        queryset = Produit.objects.select_related('category').all()
        categorie_id = self.request.query_params.get('categorie_id')
        if categorie_id:
            queryset = queryset.filter(category_id=categorie_id)
        return queryset
