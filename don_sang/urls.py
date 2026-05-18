from django.urls import path, include
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register('donneur', views.DonneurViewSet, basename='api-donneur')
router.register('hopital', views.HopitalViewSet, basename='api-hopital')
router.register('campagne', views.CampagneViewSet, basename='api-campagne')
router.register('inscription', views.InscriptionViewSet, basename='api-inscription')
router.register('demande', views.DemandeUrgenteViewSet, basename='api-demande')
router.register('don', views.DonViewSet, basename='api-don')
router.register('reponse', views.ReponseAppelViewSet, basename='api-reponse')

urlpatterns = [
    # Auth
    path('',          views.accueil_don,      name='accueil_don'),
    path('login/',    views.login_don,         name='login_don'),
    path('logout/',   views.logout_don,        name='logout_don'),
    path('register/donneur/', views.register_donneur, name='register_donneur'),
    path('register/hopital/', views.register_hopital, name='register_hopital'),

    # Profil (tous)
    path('profil/',   views.modifier_profil,  name='modifier_profil'),

    # ── Donneur ──
    path('donneur/',              views.dashboard_donneur,  name='dashboard_donneur'),
    path('donneur/don/nouveau/',  views.enregistrer_don,    name='enregistrer_don'),
    path('donneur/don/<int:don_id>/modifier/',  views.modifier_don,   name='modifier_don'),
    path('donneur/don/<int:don_id>/supprimer/', views.supprimer_don,  name='supprimer_don'),
    path('donneur/demandes/',     views.liste_demandes,     name='liste_demandes'),
    path('donneur/demandes/<int:demande_id>/repondre/', views.repondre_appel, name='repondre_appel'),
    path('donneur/campagnes/',    views.liste_campagnes,    name='liste_campagnes'),
    path('donneur/campagnes/<int:campagne_id>/inscrire/',  views.inscrire_campagne,  name='inscrire_campagne'),
    path('donneur/inscriptions/<int:ins_id>/annuler/',     views.annuler_inscription, name='annuler_inscription'),

    # ── Hôpital ──
    path('hopital/',              views.dashboard_hopital,  name='dashboard_hopital'),
    path('hopital/demande/nouvelle/',             views.publier_demande,   name='publier_demande'),
    path('hopital/demande/<int:demande_id>/modifier/',  views.modifier_demande,  name='modifier_demande'),
    path('hopital/demande/<int:demande_id>/supprimer/', views.supprimer_demande, name='supprimer_demande'),
    path('hopital/demande/<int:demande_id>/cloturer/',  views.cloturer_demande,  name='cloturer_demande'),
    path('hopital/demande/<int:demande_id>/reponses/',  views.reponses_demande,  name='reponses_demande'),
    path('hopital/don/<int:don_id>/confirmer/',         views.confirmer_don,     name='confirmer_don'),
    path('hopital/campagne/nouvelle/',            views.creer_campagne,    name='creer_campagne'),
    path('hopital/campagne/<int:campagne_id>/',         views.detail_campagne_hopital, name='detail_campagne_hopital'),
    path('hopital/campagne/<int:campagne_id>/modifier/', views.modifier_campagne, name='modifier_campagne'),
    path('hopital/campagne/<int:campagne_id>/supprimer/', views.supprimer_campagne, name='supprimer_campagne'),

    # ── Admin ──
    path('admin-bc/',              views.admin_dashboard,          name='admin_dashboard'),
    path('admin-bc/donneurs/',     views.admin_donneurs,           name='admin_donneurs'),
    path('admin-bc/hopitaux/',     views.admin_hopitaux,           name='admin_hopitaux'),
    path('admin-bc/campagnes/',    views.admin_campagnes,          name='admin_campagnes'),
    path('admin-bc/campagne/<int:campagne_id>/supprimer/', views.admin_supprimer_campagne, name='admin_supprimer_campagne'),
    path('admin-bc/hopital/<int:hopital_id>/valider/',    views.valider_hopital,          name='valider_hopital'),
    path('admin-bc/hopital/<int:hopital_id>/invalider/',  views.invalider_hopital,        name='invalider_hopital'),
    path('admin-bc/hopital/<int:hopital_id>/supprimer/',  views.admin_supprimer_hopital,  name='admin_supprimer_hopital'),
    path('admin-bc/donneur/<int:donneur_id>/supprimer/',  views.admin_supprimer_donneur,  name='admin_supprimer_donneur'),
    path('admin-bc/export/donneurs/', views.export_donneurs_csv,   name='export_donneurs_csv'),
    
    # API REST
    path('api/', include(router.urls)),
]
