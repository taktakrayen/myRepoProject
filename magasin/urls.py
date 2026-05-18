from django.urls import path, include
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register('categorie', views.CategorieViewset, basename='categorie')
router.register('produit', views.ProduitViewset, basename='produit')

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('magasin/', views.vitrine_filtree, name='vitrine'),
    path('magasin/login/', views.login_view, name='login'),
    path('magasin/logout/', views.logout_view, name='logout'),
    path('magasin/register/', views.register_view, name='register'),
    path('magasin/panier/', views.panier, name='panier'),
    path('magasin/panier/ajouter/<int:produit_id>/', views.ajouter_panier, name='ajouter_panier'),
    path('magasin/panier/supprimer/<int:ligne_id>/', views.supprimer_ligne, name='supprimer_ligne'),
    path('magasin/adresses/', views.mes_adresses, name='mes_adresses'),
    path('magasin/checkout/livraison/', views.checkout_livraison, name='checkout_livraison'),
    path('magasin/checkout/paiement/', views.checkout_paiement, name='checkout_paiement'),
    path('magasin/checkout/confirmation/', views.confirmation, name='confirmation'),
    
    # Nouvelles URLs
    path('magasin/livreur/login/', views.login_livreur, name='login_livreur'),
    path('magasin/livreur/dashboard/', views.dashboard_livreur, name='dashboard_livreur'),
    path('magasin/mes-commandes/', views.mes_commandes, name='mes_commandes'),
    path('magasin/profil/', views.modifier_profil, name='modifier_profil'),
    
    path('magasin/api/', include(router.urls)),
]
