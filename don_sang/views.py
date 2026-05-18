import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Count
from django.http import HttpResponse
from django.utils import timezone

from .models import (
    Donneur, Hopital, DemandeUrgente, Don,
    Campagne, Inscription, ReponseAppel, COMPATIBILITE
)
from .forms import (
    LoginForm, InscriptionDonneurForm, InscriptionHopitalForm,
    ProfilUserForm, ProfilDonneurForm, ProfilHopitalForm,
    DonForm, DemandeUrgenteForm, CampagneForm,
    InscriptionCampagneForm, RechercheDemandeForm
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_role(user):
    if not user.is_authenticated:
        return None
    if user.is_staff:
        return 'admin'
    if hasattr(user, 'donneur'):
        return 'donneur'
    if hasattr(user, 'hopital'):
        return 'hopital'
    return None


def role_required(role):
    def decorator(fn):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login_don')
            if get_role(request.user) != role:
                messages.error(request, "Accès refusé.")
                return redirect('accueil_don')
            return fn(request, *args, **kwargs)
        wrapper.__name__ = fn.__name__
        return wrapper
    return decorator


# ── Auth ──────────────────────────────────────────────────────────────────────

def accueil_don(request):
    demandes  = DemandeUrgente.objects.filter(statut='active').select_related('hopital').order_by('-date_publication')[:6]
    # Récupérer les campagnes qui ne sont pas expirées
    all_campagnes = Campagne.objects.filter(hopital__valide=True).order_by('date')
    campagnes = [c for c in all_campagnes if not c.est_expiree()][:4]
    stats = {
        'donneurs': Donneur.objects.filter(actif=True).count(),
        'hopitaux': Hopital.objects.filter(valide=True).count(),
        'dons':     Don.objects.filter(valide=True).count(),
        'demandes': DemandeUrgente.objects.filter(statut='active').count(),
    }
    return render(request, 'don_sang/accueil.html', {
        'demandes': demandes, 'campagnes': campagnes, 'stats': stats,
        'role': get_role(request.user),
    })


def login_don(request):
    if request.user.is_authenticated:
        return redirect('accueil_don')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request,
                            username=form.cleaned_data['username'],
                            password=form.cleaned_data['password'])
        if user:
            login(request, user)
            return redirect(request.GET.get('next', 'accueil_don'))
        messages.error(request, "Identifiants incorrects.")
    return render(request, 'don_sang/login.html', {'form': form})


def logout_don(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('accueil_don')


def register_donneur(request):
    if request.user.is_authenticated:
        return redirect('accueil_don')
    form = InscriptionDonneurForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        d = form.cleaned_data
        user = User.objects.create_user(
            username=d['username'], email=d.get('email',''),
            password=d['password1'],
            first_name=d['first_name'], last_name=d['last_name']
        )
        Donneur.objects.create(
            user=user, groupe_sanguin=d['groupe_sanguin'],
            sexe=d['sexe'], date_naissance=d['date_naissance'],
            ville=d['ville'], telephone=d.get('telephone','')
        )
        login(request, user)
        messages.success(request, f"Bienvenue {user.first_name} ! Votre compte donneur est créé.")
        return redirect('dashboard_donneur')
    return render(request, 'don_sang/register_donneur.html', {'form': form})


def register_hopital(request):
    if request.user.is_authenticated:
        return redirect('accueil_don')
    form = InscriptionHopitalForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        d = form.cleaned_data
        user = User.objects.create_user(
            username=d['username'], email=d.get('email',''), password=d['password1']
        )
        Hopital.objects.create(
            user=user, nom=d['nom'], adresse=d['adresse'],
            ville=d['ville'], agrement=d['agrement'],
            telephone=d.get('telephone','')
        )
        login(request, user)
        messages.info(request, "Votre compte hôpital est en attente de validation par l'administrateur.")
        return redirect('dashboard_hopital')
    return render(request, 'don_sang/register_hopital.html', {'form': form})


# ── Profil (tous les rôles) ───────────────────────────────────────────────────

@login_required(login_url='/don_sang/login/')
def modifier_profil(request):
    user_form = ProfilUserForm(request.POST or None, instance=request.user)
    role = get_role(request.user)
    extra_form = None

    if role == 'donneur':
        extra_form = ProfilDonneurForm(request.POST or None, instance=request.user.donneur)
    elif role == 'hopital':
        extra_form = ProfilHopitalForm(request.POST or None, instance=request.user.hopital)

    if request.method == 'POST':
        forms_valid = user_form.is_valid()
        if extra_form:
            forms_valid = forms_valid and extra_form.is_valid()
        if forms_valid:
            user_form.save()
            if extra_form:
                extra_form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            if role == 'donneur':
                return redirect('dashboard_donneur')
            elif role == 'hopital':
                return redirect('dashboard_hopital')
            return redirect('admin_dashboard')

    return render(request, 'don_sang/modifier_profil.html', {
        'user_form': user_form, 'extra_form': extra_form, 'role': role
    })


# ── Espace Donneur ────────────────────────────────────────────────────────────

@role_required('donneur')
def dashboard_donneur(request):
    donneur = request.user.donneur
    dons    = Don.objects.filter(donneur=request.user).order_by('-date_don')[:5]
    groupes_compat = COMPATIBILITE.get(donneur.groupe_sanguin, [donneur.groupe_sanguin])
    demandes = DemandeUrgente.objects.filter(
        statut='active', hopital__valide=True,
        groupe_sanguin__in=groupes_compat
    ).select_related('hopital').order_by('delai')[:5]
    # Récupérer les campagnes actives (non expirées)
    all_campagnes = Campagne.objects.filter(hopital__valide=True).order_by('date')
    campagnes = [c for c in all_campagnes if not c.est_expiree()][:4]
    mes_reponses = ReponseAppel.objects.filter(donneur=request.user).select_related('demande__hopital').order_by('-date_reponse')[:5]
    mes_inscriptions = Inscription.objects.filter(donneur=request.user).select_related('campagne').order_by('campagne__date')[:4]
    return render(request, 'don_sang/dashboard_donneur.html', {
        'donneur': donneur, 'dons': dons, 'demandes': demandes,
        'campagnes': campagnes, 'mes_reponses': mes_reponses,
        'mes_inscriptions': mes_inscriptions,
    })


@role_required('donneur')
def enregistrer_don(request):
    donneur = request.user.donneur
    if not donneur.est_eligible():
        messages.warning(request, f"Vous n'êtes pas encore éligible. Prochaine date : {donneur.prochaine_date_eligibilite()}.")
        return redirect('dashboard_donneur')
    form = DonForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        don = form.save(commit=False)
        don.donneur = request.user
        don.save()
        messages.success(request, "✅ Don enregistré ! L'hôpital le confirmera après votre passage.")
        return redirect('dashboard_donneur')
    return render(request, 'don_sang/enregistrer_don.html', {'form': form})


@role_required('donneur')
def modifier_don(request, don_id):
    don = get_object_or_404(Don, id=don_id, donneur=request.user)
    if don.confirme_hopital:
        messages.error(request, "Ce don a déjà été confirmé par l'hôpital, il ne peut plus être modifié.")
        return redirect('dashboard_donneur')
    form = DonForm(request.POST or None, instance=don)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Don mis à jour.")
        return redirect('dashboard_donneur')
    return render(request, 'don_sang/modifier_don.html', {'form': form, 'don': don})


@role_required('donneur')
def supprimer_don(request, don_id):
    don = get_object_or_404(Don, id=don_id, donneur=request.user)
    if don.confirme_hopital:
        messages.error(request, "Ce don a déjà été confirmé, il ne peut pas être supprimé.")
        return redirect('dashboard_donneur')
    if request.method == 'POST':
        don.delete()
        messages.info(request, "Don supprimé.")
        return redirect('dashboard_donneur')
    return render(request, 'don_sang/supprimer_don.html', {'don': don})


@role_required('donneur')
def liste_demandes(request):
    donneur = request.user.donneur
    groupes_compat = COMPATIBILITE.get(donneur.groupe_sanguin, [donneur.groupe_sanguin])
    form     = RechercheDemandeForm(request.GET or None)
    demandes = DemandeUrgente.objects.filter(
        statut='active', hopital__valide=True,
        groupe_sanguin__in=groupes_compat
    ).select_related('hopital')
    if form.is_valid():
        if form.cleaned_data.get('groupe_sanguin'):
            demandes = demandes.filter(groupe_sanguin=form.cleaned_data['groupe_sanguin'])
        if form.cleaned_data.get('ville'):
            demandes = demandes.filter(hopital__ville__icontains=form.cleaned_data['ville'])
    deja_repondu = set(ReponseAppel.objects.filter(donneur=request.user).values_list('demande_id', flat=True))
    return render(request, 'don_sang/liste_demandes.html', {
        'demandes': demandes, 'form': form,
        'deja_repondu': deja_repondu,
        'eligible': donneur.est_eligible(),
    })


@role_required('donneur')
def repondre_appel(request, demande_id):
    donneur = request.user.donneur
    if not donneur.est_eligible():
        messages.error(request, "Vous n'êtes pas éligible au don actuellement.")
        return redirect('liste_demandes')
    demande = get_object_or_404(DemandeUrgente, id=demande_id, statut='active')
    if ReponseAppel.objects.filter(demande=demande, donneur=request.user).exists():
        messages.warning(request, "Vous avez déjà répondu à cet appel.")
    else:
        ReponseAppel.objects.create(demande=demande, donneur=request.user, statut='confirme')
        messages.success(request, f"✅ Réponse envoyée à {demande.hopital.nom}. Présentez-vous avant le {demande.delai}.")
    return redirect('liste_demandes')


@role_required('donneur')
def liste_campagnes(request):
    # Récupérer les campagnes non expirées et des hôpitaux validés
    all_campagnes = Campagne.objects.filter(hopital__valide=True).order_by('date')
    campagnes = [c for c in all_campagnes if not c.est_expiree()]
    mes_ids = set(Inscription.objects.filter(donneur=request.user).values_list('campagne_id', flat=True))
    return render(request, 'don_sang/liste_campagnes.html', {'campagnes': campagnes, 'mes_ids': mes_ids})


@role_required('donneur')
def inscrire_campagne(request, campagne_id):
    campagne = get_object_or_404(Campagne, id=campagne_id)
    if campagne.est_expiree():
        messages.error(request, "Cette campagne a expiré.")
        return redirect('liste_campagnes')
    if campagne.est_complete():
        messages.error(request, "Cette campagne est complète.")
        return redirect('liste_campagnes')
    if Inscription.objects.filter(campagne=campagne, donneur=request.user).exists():
        messages.warning(request, "Vous êtes déjà inscrit à cette campagne.")
        return redirect('liste_campagnes')
    form = InscriptionCampagneForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        ins = form.save(commit=False)
        ins.campagne = campagne
        ins.donneur  = request.user
        ins.save()
        messages.success(request, f"✅ Inscription confirmée pour {campagne.nom} !")
        return redirect('dashboard_donneur')
    return render(request, 'don_sang/inscrire_campagne.html', {'form': form, 'campagne': campagne})


@role_required('donneur')
def annuler_inscription(request, ins_id):
    ins = get_object_or_404(Inscription, id=ins_id, donneur=request.user)
    if request.method == 'POST':
        ins.delete()
        messages.info(request, "Inscription annulée.")
        return redirect('dashboard_donneur')
    return render(request, 'don_sang/annuler_inscription.html', {'inscription': ins})


# ── Espace Hôpital ────────────────────────────────────────────────────────────

@role_required('hopital')
def dashboard_hopital(request):
    hopital   = request.user.hopital
    demandes  = DemandeUrgente.objects.filter(hopital=hopital).order_by('-date_publication')
    campagnes = Campagne.objects.filter(hopital=hopital).order_by('-date')
    # Dons à confirmer
    dons_a_confirmer = Don.objects.filter(hopital=hopital, confirme_hopital=False, valide=True)
    return render(request, 'don_sang/dashboard_hopital.html', {
        'hopital': hopital, 'demandes': demandes,
        'campagnes': campagnes, 'dons_a_confirmer': dons_a_confirmer,
    })


@role_required('hopital')
def publier_demande(request):
    hopital = request.user.hopital
    if not hopital.valide:
        messages.error(request, "Votre compte n'est pas encore validé.")
        return redirect('dashboard_hopital')
    form = DemandeUrgenteForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        d = form.save(commit=False)
        d.hopital = hopital
        d.save()
        messages.success(request, "✅ Demande urgente publiée.")
        return redirect('dashboard_hopital')
    return render(request, 'don_sang/publier_demande.html', {'form': form})


@role_required('hopital')
def modifier_demande(request, demande_id):
    hopital = request.user.hopital
    demande = get_object_or_404(DemandeUrgente, id=demande_id, hopital=hopital)
    form = DemandeUrgenteForm(request.POST or None, instance=demande)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Demande mise à jour.")
        return redirect('dashboard_hopital')
    return render(request, 'don_sang/modifier_demande.html', {'form': form, 'demande': demande})


@role_required('hopital')
def supprimer_demande(request, demande_id):
    hopital = request.user.hopital
    demande = get_object_or_404(DemandeUrgente, id=demande_id, hopital=hopital)
    if request.method == 'POST':
        demande.delete()
        messages.info(request, "Demande supprimée.")
        return redirect('dashboard_hopital')
    return render(request, 'don_sang/supprimer_demande.html', {'demande': demande})


@role_required('hopital')
def cloturer_demande(request, demande_id):
    hopital = request.user.hopital
    demande = get_object_or_404(DemandeUrgente, id=demande_id, hopital=hopital)
    demande.statut = 'cloturee'
    demande.save()
    messages.info(request, "Demande clôturée.")
    return redirect('dashboard_hopital')


@role_required('hopital')
def reponses_demande(request, demande_id):
    hopital = request.user.hopital
    demande = get_object_or_404(DemandeUrgente, id=demande_id, hopital=hopital)
    reponses = demande.reponses.select_related('donneur__donneur').order_by('-date_reponse')
    return render(request, 'don_sang/reponses_demande.html', {'demande': demande, 'reponses': reponses})


@role_required('hopital')
def confirmer_don(request, don_id):
    """L'hôpital confirme qu'un donneur est bien venu donner."""
    hopital = request.user.hopital
    don = get_object_or_404(Don, id=don_id, hopital=hopital)
    don.confirme_hopital = True
    don.date_confirmation = timezone.now()
    don.save()
    messages.success(request, f"✅ Don de {don.donneur.get_full_name() or don.donneur.username} confirmé !")
    return redirect('dashboard_hopital')


@role_required('hopital')
def creer_campagne(request):
    hopital = request.user.hopital
    if not hopital.valide:
        messages.error(request, "Votre compte n'est pas encore validé.")
        return redirect('dashboard_hopital')
    form = CampagneForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            c = form.save(commit=False)
            c.hopital = hopital
            c.save()
            messages.success(request, "✅ Campagne créée.")
            return redirect('dashboard_hopital')
        else:
            # Afficher les erreurs de validation
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"❌ {error}")
    return render(request, 'don_sang/creer_campagne.html', {'form': form})


@role_required('hopital')
def modifier_campagne(request, campagne_id):
    hopital  = request.user.hopital
    campagne = get_object_or_404(Campagne, id=campagne_id, hopital=hopital)
    if campagne.est_expiree():
        messages.error(request, "Cette campagne a expiré et ne peut plus être modifiée.")
        return redirect('dashboard_hopital')
    form = CampagneForm(request.POST or None, instance=campagne)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, "Campagne mise à jour.")
            return redirect('dashboard_hopital')
        else:
            # Afficher les erreurs de validation
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"❌ {error}")
    return render(request, 'don_sang/modifier_campagne.html', {'form': form, 'campagne': campagne})


@role_required('hopital')
def supprimer_campagne(request, campagne_id):
    hopital  = request.user.hopital
    campagne = get_object_or_404(Campagne, id=campagne_id, hopital=hopital)
    if request.method == 'POST':
        campagne.delete()
        messages.info(request, "Campagne supprimée.")
        return redirect('dashboard_hopital')
    return render(request, 'don_sang/supprimer_campagne.html', {'campagne': campagne})


@role_required('hopital')
def detail_campagne_hopital(request, campagne_id):
    hopital      = request.user.hopital
    campagne     = get_object_or_404(Campagne, id=campagne_id, hopital=hopital)
    inscriptions = campagne.inscriptions.select_related('donneur__donneur').order_by('creneau_horaire')
    return render(request, 'don_sang/detail_campagne_hopital.html', {
        'campagne': campagne, 'inscriptions': inscriptions
    })


# ── Espace Admin ──────────────────────────────────────────────────────────────

@staff_member_required
def admin_dashboard(request):
    stats = {
        'donneurs':         Donneur.objects.count(),
        'hopitaux':         Hopital.objects.filter(valide=True).count(),
        'hopitaux_attente': Hopital.objects.filter(valide=False).count(),
        'dons':             Don.objects.filter(valide=True).count(),
        'demandes_actives': DemandeUrgente.objects.filter(statut='active').count(),
        'campagnes':        Campagne.objects.count(),
    }
    par_groupe = (DemandeUrgente.objects
                  .filter(statut='active')
                  .values('groupe_sanguin')
                  .annotate(n=Count('id'))
                  .order_by('-n'))
    hopitaux_attente = Hopital.objects.filter(valide=False).select_related('user')
    return render(request, 'don_sang/admin_dashboard.html', {
        'stats': stats, 'par_groupe': par_groupe,
        'hopitaux_attente': hopitaux_attente,
    })


@staff_member_required
def admin_donneurs(request):
    donneurs = Donneur.objects.select_related('user').order_by('user__last_name')
    return render(request, 'don_sang/admin_donneurs.html', {'donneurs': donneurs})


@staff_member_required
def admin_hopitaux(request):
    hopitaux = Hopital.objects.select_related('user').order_by('nom')
    return render(request, 'don_sang/admin_hopitaux.html', {'hopitaux': hopitaux})


@staff_member_required
def admin_campagnes(request):
    campagnes = Campagne.objects.select_related('hopital').order_by('-date')
    return render(request, 'don_sang/admin_campagnes.html', {'campagnes': campagnes})


@staff_member_required
def admin_supprimer_campagne(request, campagne_id):
    campagne = get_object_or_404(Campagne, id=campagne_id)
    if request.method == 'POST':
        campagne.delete()
        messages.info(request, "Campagne supprimée.")
        return redirect('admin_campagnes')
    return render(request, 'don_sang/supprimer_campagne.html', {'campagne': campagne, 'admin_mode': True})


@staff_member_required
def valider_hopital(request, hopital_id):
    hopital = get_object_or_404(Hopital, id=hopital_id)
    hopital.valide = True
    hopital.save()
    messages.success(request, f"✅ {hopital.nom} validé.")
    return redirect('admin_dashboard')


# ── API REST ──────────────────────────────────────────────────────────────────

from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from rest_framework.response import Response
from .serializers import (
    DonneurSerializer, HopitalSerializer, CampagneSerializer, 
    DemandeUrgenteSerializer, DonSerializer, InscriptionSerializer, ReponseAppelSerializer
)


class DonneurViewSet(viewsets.ReadOnlyModelViewSet):
    """API pour consulter les donneurs (lecture seule)"""
    queryset = Donneur.objects.select_related('user').all()
    serializer_class = DonneurSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['user__username', 'ville', 'groupe_sanguin']


class HopitalViewSet(viewsets.ReadOnlyModelViewSet):
    """API pour consulter les hôpitaux validés (lecture seule)"""
    queryset = Hopital.objects.filter(valide=True).select_related('user')
    serializer_class = HopitalSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nom', 'ville']


class CampagneViewSet(viewsets.ReadOnlyModelViewSet):
    """API pour consulter les campagnes de collecte"""
    serializer_class = CampagneSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nom', 'lieu', 'hopital__nom']
    
    def get_queryset(self):
        queryset = Campagne.objects.select_related('hopital').filter(hopital__valide=True)
        # Filtrer les campagnes non expirées
        from django.utils import timezone
        queryset = [c for c in queryset if not c.est_expiree()]
        return queryset


class InscriptionViewSet(viewsets.ReadOnlyModelViewSet):
    """API pour consulter les inscriptions aux campagnes"""
    queryset = Inscription.objects.select_related('campagne', 'donneur__donneur')
    serializer_class = InscriptionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Chaque utilisateur ne voit que ses inscriptions"""
        return Inscription.objects.filter(donneur=self.request.user).select_related('campagne')


class DemandeUrgenteViewSet(viewsets.ReadOnlyModelViewSet):
    """API pour consulter les demandes urgentes de sang"""
    queryset = DemandeUrgente.objects.filter(statut='active').select_related('hopital')
    serializer_class = DemandeUrgenteSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['groupe_sanguin', 'hopital__nom', 'hopital__ville']
    
    @action(detail=False, methods=['get'])
    def par_groupe(self, request):
        """Récupérer les demandes groupées par groupe sanguin"""
        from django.db.models import Count
        demandes_par_groupe = (DemandeUrgente.objects
                               .filter(statut='active')
                               .values('groupe_sanguin')
                               .annotate(count=Count('id')))
        return Response(demandes_par_groupe)


class DonViewSet(viewsets.ReadOnlyModelViewSet):
    """API pour consulter les dons enregistrés"""
    queryset = Don.objects.select_related('donneur', 'hopital').all()
    serializer_class = DonSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Chaque utilisateur ne voit que ses propres dons"""
        user = self.request.user
        if user.is_staff:
            return Don.objects.select_related('donneur', 'hopital').all()
        return Don.objects.filter(donneur=user).select_related('hopital')


class ReponseAppelViewSet(viewsets.ReadOnlyModelViewSet):
    """API pour consulter les réponses aux appels de sang"""
    queryset = ReponseAppel.objects.select_related('demande', 'donneur')
    serializer_class = ReponseAppelSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Chaque utilisateur ne voit que ses réponses"""
        return ReponseAppel.objects.filter(donneur=self.request.user).select_related('demande')


@staff_member_required
def invalider_hopital(request, hopital_id):
    hopital = get_object_or_404(Hopital, id=hopital_id)
    hopital.valide = False
    hopital.save()
    messages.warning(request, f"{hopital.nom} invalidé.")
    return redirect('admin_hopitaux')


@staff_member_required
def admin_supprimer_donneur(request, donneur_id):
    donneur = get_object_or_404(Donneur, id=donneur_id)
    if request.method == 'POST':
        donneur.user.delete()
        messages.info(request, "Compte donneur supprimé.")
        return redirect('admin_donneurs')
    return render(request, 'don_sang/admin_confirmer_suppression.html', {
        'objet': donneur, 'type': 'donneur'
    })


@staff_member_required
def admin_supprimer_hopital(request, hopital_id):
    hopital = get_object_or_404(Hopital, id=hopital_id)
    if request.method == 'POST':
        hopital.user.delete()
        messages.info(request, "Compte hôpital supprimé.")
        return redirect('admin_hopitaux')
    return render(request, 'don_sang/admin_confirmer_suppression.html', {
        'objet': hopital, 'type': 'hopital'
    })


@staff_member_required
def export_donneurs_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="donneurs.csv"'
    response.write('\ufeff')
    writer = csv.writer(response)
    writer.writerow(['Username','Prénom','Nom','Email','Groupe','Sexe','Ville','Actif','Nb dons'])
    for d in Donneur.objects.select_related('user').all():
        writer.writerow([
            d.user.username, d.user.first_name, d.user.last_name,
            d.user.email, d.groupe_sanguin, d.get_sexe_display(),
            d.ville, d.actif,
            Don.objects.filter(donneur=d.user, valide=True).count()
        ])
    return response
