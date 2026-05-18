from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Donneur, Hopital, DemandeUrgente, Don, Campagne, Inscription, ReponseAppel


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class DonneurSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Donneur
        fields = ['id', 'user', 'groupe_sanguin', 'sexe', 'date_naissance', 'ville', 'telephone', 'actif']


class HopitalSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Hopital
        fields = ['id', 'user', 'nom', 'adresse', 'ville', 'agrement', 'telephone', 'email', 'valide']


class CampagneSerializer(serializers.ModelSerializer):
    hopital = HopitalSerializer(read_only=True)
    places_restantes = serializers.SerializerMethodField()
    est_expiree = serializers.SerializerMethodField()
    
    class Meta:
        model = Campagne
        fields = ['id', 'hopital', 'nom', 'date', 'date_fin', 'date_publication', 'lieu', 'groupes_cibles', 
                  'capacite_totale', 'description', 'places_restantes', 'est_expiree']
    
    def get_places_restantes(self, obj):
        return obj.places_restantes()
    
    def get_est_expiree(self, obj):
        return obj.est_expiree()


class InscriptionSerializer(serializers.ModelSerializer):
    donneur = UserSerializer(read_only=True)
    campagne = CampagneSerializer(read_only=True)
    
    class Meta:
        model = Inscription
        fields = ['id', 'campagne', 'donneur', 'creneau_horaire', 'date_inscription', 'present']


class DemandeUrgenteSerializer(serializers.ModelSerializer):
    hopital = HopitalSerializer(read_only=True)
    nb_reponses = serializers.SerializerMethodField()
    
    class Meta:
        model = DemandeUrgente
        fields = ['id', 'hopital', 'groupe_sanguin', 'quantite', 'delai', 'description', 
                  'statut', 'date_publication', 'nb_reponses']
    
    def get_nb_reponses(self, obj):
        return obj.nb_reponses()


class ReponseAppelSerializer(serializers.ModelSerializer):
    donneur = UserSerializer(read_only=True)
    demande = DemandeUrgenteSerializer(read_only=True)
    
    class Meta:
        model = ReponseAppel
        fields = ['id', 'demande', 'donneur', 'date_reponse', 'statut']


class DonSerializer(serializers.ModelSerializer):
    donneur = UserSerializer(read_only=True)
    hopital = HopitalSerializer(read_only=True)
    
    class Meta:
        model = Don
        fields = ['id', 'donneur', 'hopital', 'date_don', 'notes', 'valide', 
                  'confirme_hopital', 'date_confirmation']
