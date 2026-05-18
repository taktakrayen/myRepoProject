# 🩸 BloodConnect API REST Documentation

## Introduction
L'API REST de BloodConnect fournit un accès programmatique aux données de gestion des dons de sang.

## Base URL
```
http://localhost:8000/don_sang/api/
```

## Authentication
- Certains endpoints nécessitent l'authentification (jeton ou session)
- Les endpoints publics sont accessibles sans authentification

## Endpoints

### 🩸 Donneurs
**URL:** `/don_sang/api/donneur/`

**Méthodes:** GET (lecture seule)

**Filtrage:** Recherche par `search` (username, ville, groupe_sanguin)

**Exemple:**
```bash
GET /don_sang/api/donneur/
GET /don_sang/api/donneur/?search=A+
GET /don_sang/api/donneur/{id}/
```

**Réponse:**
```json
{
  "id": 1,
  "user": {
    "id": 1,
    "username": "donneur1",
    "first_name": "Jean",
    "last_name": "Dupont",
    "email": "jean@example.com"
  },
  "groupe_sanguin": "A+",
  "sexe": "M",
  "date_naissance": "1990-01-15",
  "ville": "Tunis",
  "telephone": "+216 XX XXX XXX",
  "actif": true
}
```

---

### 🏥 Hôpitaux
**URL:** `/don_sang/api/hopital/`

**Méthodes:** GET (lecture seule)

**Filtrage:** Recherche par `search` (nom, ville)

**Exemple:**
```bash
GET /don_sang/api/hopital/
GET /don_sang/api/hopital/?search=Charles
GET /don_sang/api/hopital/{id}/
```

**Réponse:**
```json
{
  "id": 1,
  "user": {...},
  "nom": "Hôpital Charles Nicolle",
  "adresse": "Rue XXX",
  "ville": "Tunis",
  "agrement": "HOP-2024-001",
  "telephone": "+216 XX XXX XXX",
  "email": "contact@hospital.tn",
  "valide": true
}
```

---

### 📅 Campagnes
**URL:** `/don_sang/api/campagne/`

**Méthodes:** GET (lecture seule)

**Filtrage:** Recherche par `search` (nom, lieu, hôpital)

**Note:** Affiche uniquement les campagnes non expirées

**Exemple:**
```bash
GET /don_sang/api/campagne/
GET /don_sang/api/campagne/?search=Tunis
GET /don_sang/api/campagne/{id}/
```

**Réponse:**
```json
{
  "id": 1,
  "hopital": {...},
  "nom": "Campagne Nationale Don de Sang 2026",
  "date": "2026-06-01",
  "date_fin": "2026-06-30",
  "date_publication": "2026-05-18T09:00:00Z",
  "lieu": "Salle des fêtes",
  "groupes_cibles": "Tous les groupes",
  "capacite_totale": 50,
  "description": "Grande campagne...",
  "places_restantes": 45,
  "est_expiree": false
}
```

---

### 📋 Demandes Urgentes
**URL:** `/don_sang/api/demande/`

**Méthodes:** GET (lecture seule)

**Filtrage:** Recherche par `search` (groupe_sanguin, hôpital)

**Actions Spéciales:**
- `GET /don_sang/api/demande/par_groupe/` - Demandes groupées par groupe sanguin

**Exemple:**
```bash
GET /don_sang/api/demande/
GET /don_sang/api/demande/?search=A+
GET /don_sang/api/demande/par_groupe/
```

**Réponse:**
```json
{
  "id": 1,
  "hopital": {...},
  "groupe_sanguin": "A+",
  "quantite": 5,
  "delai": "2026-05-25",
  "description": "Intervention urgente",
  "statut": "active",
  "date_publication": "2026-05-18T10:30:00Z",
  "nb_reponses": 3
}
```

---

### 💉 Dons
**URL:** `/don_sang/api/don/`

**Authentification:** Requise

**Méthodes:** GET (lecture seule)

**Permissions:**
- Chaque donneur voit uniquement ses propres dons
- Les administrateurs voient tous les dons

**Exemple:**
```bash
GET /don_sang/api/don/
GET /don_sang/api/don/{id}/
```

**Réponse:**
```json
{
  "id": 1,
  "donneur": {...},
  "hopital": {...},
  "date_don": "2026-05-18",
  "notes": "Don sans problème",
  "valide": true,
  "confirme_hopital": true,
  "date_confirmation": "2026-05-18T11:00:00Z"
}
```

---

### 📝 Inscriptions aux Campagnes
**URL:** `/don_sang/api/inscription/`

**Authentification:** Requise

**Méthodes:** GET (lecture seule)

**Permissions:** Chaque utilisateur voit uniquement ses inscriptions

**Exemple:**
```bash
GET /don_sang/api/inscription/
GET /don_sang/api/inscription/{id}/
```

**Réponse:**
```json
{
  "id": 1,
  "campagne": {...},
  "donneur": {...},
  "creneau_horaire": "14:30:00",
  "date_inscription": "2026-05-18T09:15:00Z",
  "present": false
}
```

---

### 🔔 Réponses aux Appels
**URL:** `/don_sang/api/reponse/`

**Authentification:** Requise

**Méthodes:** GET (lecture seule)

**Permissions:** Chaque utilisateur voit uniquement ses réponses

**Exemple:**
```bash
GET /don_sang/api/reponse/
GET /don_sang/api/reponse/{id}/
```

**Réponse:**
```json
{
  "id": 1,
  "demande": {...},
  "donneur": {...},
  "date_reponse": "2026-05-18T10:45:00Z",
  "statut": "confirme"
}
```

---

## Codes de Statut HTTP

| Code | Signification |
|------|---------------|
| 200 | OK - Requête réussie |
| 400 | Bad Request - Erreur de syntaxe |
| 401 | Unauthorized - Authentification requise |
| 403 | Forbidden - Accès refusé |
| 404 | Not Found - Ressource non trouvée |
| 500 | Server Error - Erreur serveur |

---

## Pagination et Filtrage

Tous les endpoints supportent:
- **Pagination:** Par défaut, 20 résultats par page
  - `?page=1`
  - `?page_size=50`

- **Recherche:** Filtre par champs texte
  - `?search=terme`

---

## Exemples avec cURL

### Récupérer toutes les campagnes
```bash
curl -X GET "http://localhost:8000/don_sang/api/campagne/"
```

### Rechercher un hôpital
```bash
curl -X GET "http://localhost:8000/don_sang/api/hopital/?search=Charles"
```

### Récupérer ses dons (authentifié)
```bash
curl -X GET "http://localhost:8000/don_sang/api/don/" \
  -H "Authorization: Token YOUR_TOKEN"
```

### Voir les demandes par groupe sanguin
```bash
curl -X GET "http://localhost:8000/don_sang/api/demande/par_groupe/"
```

---

## Interface Web Interactive

Django REST Framework fournit une interface web interactive à:
- `http://localhost:8000/don_sang/api/` - Vue d'ensemble de l'API
- `http://localhost:8000/don_sang/api/campagne/` - Explorer les campagnes
- `http://localhost:8000/don_sang/api/demande/` - Explorer les demandes
- etc.

---

## Notes de Sécurité

⚠️ **Important:**
- Ne jamais exposer les tokens d'authentification
- Les données sensibles (numéros de téléphone, etc.) sont incluses
- Utiliser HTTPS en production
- Implémenter une limite de taux (rate limiting)
- Valider toutes les entrées

---

## Support

Pour des questions ou des rapports de bugs, contactez l'administrateur du projet.
