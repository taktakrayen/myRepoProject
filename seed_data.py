"""
Données de test BloodConnect — exécuter avec : python seed_data.py
(depuis le dossier du projet, avec le venv activé)
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from django.contrib.auth.models import User, Group
from don_sang.models import Donneur, Hopital, DemandeUrgente, Don, Campagne, Inscription, ReponseAppel
from magasin.models import Category, Produit, Fournisseur, Adresse, Commande, LigneCommande
from datetime import date, timedelta

print("🧹 Nettoyage...")
# Ne pas supprimer l'admin existant
for M in [Inscription, ReponseAppel, Don, Campagne, DemandeUrgente]:
    M.objects.all().delete()
Donneur.objects.all().delete()
Hopital.objects.all().delete()
User.objects.filter(is_superuser=False).delete()

# ── Admin ────────────────────────────────────────────────────────────────────
print("👤 Création admin...")
admin, created = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@bloodconnect.tn',
        'is_superuser': True,
        'is_staff': True
    }
)
if created:
    admin.set_password('admin123')
    admin.save()

# ── Hôpitaux ─────────────────────────────────────────────────────────────────
print("🏥 Création hôpitaux...")
hop_data = [
    ('hopital_charles', 'hopital123', 'Hôpital Charles Nicolle', 'Avenue 9 Avril', 'Tunis', 'AGR-2024-001', '71578000'),
    ('hopital_rabta',   'hopital123', 'Hôpital La Rabta',        'Jabbari, Bab Saadoun', 'Tunis', 'AGR-2024-002', '71562000'),
]
hopitaux = []
for uname, pwd, nom, adresse, ville, agr, tel in hop_data:
    u = User.objects.create_user(uname, f'{uname}@hopital.tn', pwd)
    h = Hopital.objects.create(user=u, nom=nom, adresse=adresse, ville=ville,
                                agrement=agr, telephone=tel, valide=True)
    hopitaux.append(h)
    print(f"  ✅ {nom}  →  {uname} / {pwd}")

# ── Donneurs ─────────────────────────────────────────────────────────────────
print("🩸 Création donneurs...")
donneurs_data = [
    ('ahmed_b',  'donneur123', 'Ahmed',  'Ben Ali',   'A+','M', date(1990,5,15),  'Tunis',   '21234567'),
    ('sonia_k',  'donneur123', 'Sonia',  'Khelifi',   'O-','F', date(1995,8,22),  'Sfax',    '22345678'),
    ('omar_t',   'donneur123', 'Omar',   'Trabelsi',  'B+','M', date(1988,3,10),  'Sousse',  '23456789'),
    ('lilia_m',  'donneur123', 'Lilia',  'Mansouri',  'AB+','F',date(1998,11,5),  'Tunis',   '24567890'),
    ('karim_g',  'donneur123', 'Karim',  'Gharbi',    'O+','M', date(1992,7,30),  'Bizerte', '25678901'),
    ('nadia_r',  'donneur123', 'Nadia',  'Rouissi',   'A-','F', date(1994,2,18),  'Tunis',   '26789012'),
]
donneurs = []
today = date.today()
for uname, pwd, fn, ln, gs, sx, dob, ville, tel in donneurs_data:
    u = User.objects.create_user(uname, f'{uname}@mail.tn', pwd, first_name=fn, last_name=ln)
    d = Donneur.objects.create(user=u, groupe_sanguin=gs, sexe=sx, date_naissance=dob,
                                ville=ville, telephone=tel)
    donneurs.append(d)
    print(f"  ✅ {fn} {ln} ({gs})  →  {uname} / {pwd}")

# ── Dons ─────────────────────────────────────────────────────────────────────
print("📋 Enregistrement de dons...")
Don.objects.create(donneur=donneurs[0].user, hopital=hopitaux[0],
                   date_don=today-timedelta(days=90), valide=True, confirme_hopital=True)
Don.objects.create(donneur=donneurs[2].user, hopital=hopitaux[1],
                   date_don=today-timedelta(days=60), valide=True, confirme_hopital=True)
Don.objects.create(donneur=donneurs[4].user, hopital=hopitaux[0],
                   date_don=today-timedelta(days=30), valide=True, confirme_hopital=False)

# ── Demandes urgentes ─────────────────────────────────────────────────────────
print("🚨 Demandes urgentes...")
DemandeUrgente.objects.create(hopital=hopitaux[0], groupe_sanguin='O-', quantite=5,
    delai=today+timedelta(days=3), description="Patient en chirurgie cardiaque, besoin critique.", statut='active')
DemandeUrgente.objects.create(hopital=hopitaux[0], groupe_sanguin='A+', quantite=3,
    delai=today+timedelta(days=7), description="Service de maternité — stock A+ critique.", statut='active')
DemandeUrgente.objects.create(hopital=hopitaux[1], groupe_sanguin='B+', quantite=8,
    delai=today+timedelta(days=5), description="Plusieurs opérations programmées cette semaine.", statut='active')
print("  ✅ 3 demandes créées")

# ── Campagne ──────────────────────────────────────────────────────────────────
print("📅 Campagne...")
Campagne.objects.create(hopital=hopitaux[0], nom="Campagne Nationale Don de Sang 2026",
    date=today+timedelta(days=14), lieu="Salle des fêtes, Hôpital Charles Nicolle, Tunis",
    groupes_cibles="Tous les groupes", capacite_totale=50,
    description="Grande campagne ouverte à tous les donneurs éligibles.")
print("  ✅ Campagne créée")

print("\n" + "="*55)
print("✅ Données de test créées avec succès !")
print("="*55)
print("\n🔑 Comptes :")
print(f"  {'admin':<18} / admin123      (superuser)")
for uname, pwd, fn, ln, *_ in donneurs_data:
    print(f"  {uname:<18} / {pwd}  (donneur)")
for uname, pwd, nom, *_ in hop_data:
    print(f"  {uname:<18} / {pwd}  (hôpital validé)")

# ── Livreurs (Magasin) ─────────────────────────────────────────────────────────
print("\n🚚 Création du groupe livreur et livreurs...")
livreur_group, _ = Group.objects.get_or_create(name='livreur')

livreur_data = [
    ('livreur_tunisia', 'livreur123', 'Mohamed', 'Habib'),
    ('livreur_fast', 'livreur123', 'Fatima', 'Ali'),
    ('livreur_express', 'livreur123', 'Jamal', 'Medjahed'),
]
for uname, pwd, fn, ln in livreur_data:
    u = User.objects.create_user(uname, f'{uname}@livraison.tn', pwd, first_name=fn, last_name=ln)
    u.groups.add(livreur_group)
    print(f"  ✅ {fn} {ln}  →  {uname} / {pwd}")

# ── Produits de test (Magasin) ─────────────────────────────────────────────────────
print("\n🛍️ Création de produits de test...")
# Créer des catégories
cat_alimentaire, _ = Category.objects.get_or_create(name='Al')
cat_meuble, _ = Category.objects.get_or_create(name='Mb')
cat_vetement, _ = Category.objects.get_or_create(name='Vt')

# Créer un fournisseur
fournisseur, _ = Fournisseur.objects.get_or_create(
    nom='Fournisseur Principal',
    defaults={'address': 'Tunis', 'email': 'fournisseur@example.tn', 'telephone': '71234567'}
)

# Créer des produits
products_data = [
    ('Riz 1kg', 'Riz de qualité premium', 2.500, 'em', 'Al', 50),
    ('Pâtes 500g', 'Pâtes italiennes', 1.800, 'em', 'Al', 75),
    ('Chaise en bois', 'Chaise confortable', 45.000, 'em', 'Mb', 15),
    ('Table basse', 'Table design moderne', 120.000, 'em', 'Mb', 8),
    ('T-shirt blanc', 'T-shirt 100% coton', 12.000, 'em', 'Vt', 40),
    ('Jean bleu', 'Jean denim premium', 35.000, 'em', 'Vt', 25),
]

for libelle, desc, prix, type_prod, cat_name, stock in products_data:
    cat = Category.objects.get(name=cat_name)
    Produit.objects.create(
        libelle=libelle,
        description=desc,
        prix=prix,
        type=type_prod,
        category=cat,
        fournisseur=fournisseur,
        quantite_stock=stock
    )
    print(f"  ✅ {libelle} (Stock: {stock})")

print("\n" + "="*55)
print("✅ Toutes les données de test créées avec succès !")
print("="*55)
print("\n🔑 Comptes magasin :")
for uname, pwd, fn, ln in livreur_data:
    print(f"  {uname:<18} / {pwd}  (livreur)")
print()
