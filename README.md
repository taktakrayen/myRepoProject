# 🩸 BloodConnect + 🛒 Magasin — Projet Django 2026

Projet multi-applications Django : **Don de Sang** (BloodConnect) + **Magasin** (e-commerce).

---

## 🚀 Installation & Lancement

```bash
# 1. Extraire le zip et entrer dans le dossier
cd projet_final

# 2. Créer un environnement virtuel
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Appliquer les migrations
python manage.py migrate

# 5. Charger les données de test BloodConnect
python seed_data.py

# 6. Lancer le serveur
python manage.py runserver
```

Accéder à : **http://127.0.0.1:8000**

---

## 🗂️ Menu principal

| URL | Application |
|-----|-------------|
| `/` | Page d'accueil du site (liens vers les deux apps) |
| `/don_sang/` | BloodConnect — Don de Sang |
| `/magasin/` | Magasin e-commerce |
| `/admin/` | Interface Django Admin |

---

## 🩸 BloodConnect — Don de Sang

### 🔑 Comptes de test

| Rôle | Login | Mot de passe |
|------|-------|--------------|
| Administrateur | `admin` | `admin123` |
| Donneur A+ | `ahmed_b` | `donneur123` |
| Donneur O- | `sonia_k` | `donneur123` |
| Donneur B+ | `omar_t` | `donneur123` |
| Donneur AB+ | `lilia_m` | `donneur123` |
| Donneur O+ | `karim_g` | `donneur123` |
| Donneur A- | `nadia_r` | `donneur123` |
| Hôpital 1 | `hopital_charles` | `hopital123` |
| Hôpital 2 | `hopital_rabta` | `hopital123` |

### 👥 Fonctionnalités par rôle

#### 🩸 Donneur
- Inscription avec profil médical complet
- Tableau de bord avec éligibilité calculée (56j homme / 84j femme)
- Choisir un hôpital et s'inscrire à une campagne pour donner
- Enregistrer un don (l'hôpital le confirmera après passage)
- Modifier / supprimer un don non confirmé
- Répondre aux appels urgents compatibles
- Inscription aux campagnes avec créneau horaire
- Annuler une inscription à une campagne
- **Modifier son profil** à tout moment

#### 🏥 Hôpital
- Inscription avec numéro d'agrément (validé par admin)
- Publier / modifier / supprimer des demandes urgentes
- Créer / modifier / supprimer des campagnes de collecte
- **Confirmer les dons** des donneurs venus à l'hôpital
- Voir les réponses aux appels urgents
- Voir les inscrits aux campagnes
- **Modifier son profil** à tout moment

#### ⚙️ Administrateur
- Tableau de bord avec statistiques globales
- **Valider / invalider** les comptes hospitaliers
- **Supprimer** des donneurs, hôpitaux, campagnes
- Voir la liste des donneurs et hôpitaux
- Export CSV des donneurs
- Accès à l'interface Django Admin complète

### 🔴 Règles métier
- Délai entre dons : **56 jours** (homme) / **84 jours** (femme)
- Compatibilité sanguine respectée pour les appels
- Hôpital doit être **validé par l'admin** pour publier
- Donneur doit être **éligible** pour répondre à un appel
- Capacité maximale par campagne respectée

---

## 🛒 Magasin

Application e-commerce avec produits, catégories, fournisseurs, commandes, livraison et paiement.

---

## 🛠️ Technologies
- **Backend** : Django 4.x + Django REST Framework
- **Base de données** : SQLite (dev)
- **Frontend** : Bootstrap 5 + Bootstrap Icons
- **Auth** : Django native (3 rôles : Admin, Donneur, Hôpital)
