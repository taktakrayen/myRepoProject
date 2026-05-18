from rest_framework import serializers
from magasin.models import Category, Produit


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class ProduitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produit
        fields = ['id', 'libelle', 'description', 'prix', 'category']
