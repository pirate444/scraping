# Mini Projet 4 - Ghost in the Browser
## M4-C2: Détection et blocage d'un scraper

**Étudiant:** chouayeb benltaief  
**Classe:** 3LI - ESSTHS  
**Année:** 2025/2026  
**Responsable:** Ala Eddine KHARRAT

---

## 📋 Description du Projet

Ce projet implémente une **application Web dynamique complète** avec des **mécanismes avancés de détection et de protection contre le scraping automatisé**. L'application reste pleinement fonctionnelle pour les utilisateurs humains légitimes tout en détectant et bloquant les tentatives d'extraction automatisée de données.

---

## 🎯 Objectifs Réalisés

### ✅ Application Web Fonctionnelle
- **Menu de navigation complet** avec 4 sections principales
- **3+ pages dynamiques** : Home, Dashboard, Documents, Profile
- **Système d'authentification** avec gestion de session
- **Interface utilisateur moderne** et responsive

### ✅ Mécanismes de Détection
1. **Analyse comportementale** - Détection de patterns suspects
2. **Rate limiting** - Limitation du nombre de requêtes par période
3. **Validation User-Agent** - Détection de signatures de scrapers
4. **Validation des headers HTTP** - Vérification des headers navigateur
5. **Challenges JavaScript** - Vérification d'un navigateur réel
6. **Tracking IP** - Blocage temporaire des IPs suspectes

### ✅ Protections Implémentées
- Blocage automatique après violations répétées
- Système de challenge pour différencier humain/bot
- Protection des données sensibles
- Blocage temporaire des IPs (15 minutes)
- Logs détaillés des tentatives

---

## 🏗️ Architecture Technique

### Technologies Utilisées
- **Backend:** Python 3.x + Flask
- **Frontend:** HTML5, CSS3, JavaScript
- **Scraping Test:** Python + Requests + BeautifulSoup

### Structure du Projet
```
project/
│
├── app.py                    # Application Web principale
├── test_scraper.py          # Suite de tests du scraper
├── requirements.txt         # Dépendances Python
└── README.md               # Documentation
```

---

## 🚀 Installation et Exécution

### Prérequis
```bash
Python 3.8 ou supérieur
```

### Installation des Dépendances
```bash
pip install flask requests beautifulsoup4
```

Ou avec requirements.txt:
```bash
pip install -r requirements.txt
```

### Lancement de l'Application

**Terminal 1 - Application Web:**
```bash
python app.py
```
L'application sera accessible sur: `http://127.0.0.1:5000`

**Terminal 2 - Test du Scraper:**
```bash
python test_scraper.py
```

---

## 🔐 Comptes de Test

| Username | Password  | Rôle  |
|----------|-----------|-------|
| admin    | admin123  | Admin |
| user     | user123   | User  |

---

## 🛡️ Mécanismes de Protection Détaillés

### 1. Rate Limiting
- **Limite:** 10 requêtes par 60 secondes
- **Action:** Challenge JavaScript après dépassement
- **Blocage:** IP bloquée après 3 violations

### 2. Détection User-Agent
- Détection des User-Agents manquants
- Identification des signatures de scrapers courants:
  - `python-requests`
  - `scrapy`
  - `wget`
  - `curl`
  - `bot`, `crawler`, `spider`

### 3. Validation des Headers
- Vérification de la présence des headers navigateur:
  - `Accept`
  - `Accept-Language`
  - `Accept-Encoding`
- Comptabilisation des violations

### 4. Challenge JavaScript
- Token unique généré par requête
- Timeout de 30 secondes
- Vérification côté client et serveur
- Impossible à contourner par scraper simple

### 5. Analyse Comportementale
- Détection de requêtes trop rapides (< 1 seconde)
- Tracking du nombre de violations
- Historique des requêtes par IP

### 6. Blocage IP
- Blocage temporaire (15 minutes)
- Après 3 violations cumulées
- Affichage d'un message explicite

---

## 🧪 Tests Automatisés

Le script `test_scraper.py` effectue 7 tests différents:

### Test 1: Basic Scraping
Tentative d'accès simple à la page d'accueil

### Test 2: Rate Limiting
15 requêtes rapides pour déclencher la limite

### Test 3: Missing User-Agent
Requête sans header User-Agent

### Test 4: Scraper User-Agent
Test avec différents User-Agents de scrapers

### Test 5: Login & Document Scraping
Tentative de connexion et extraction de documents

### Test 6: API Endpoint Scraping
Extraction de données via endpoint JSON

### Test 7: Bypass Attempt
Tentative de contournement avec headers légitimes

---

## 📊 Résultats Attendus

### Taux de Détection
- **Objectif:** > 80% des tentatives bloquées
- **Tests automatisés:** 7 scénarios différents
- **Métriques:** Success rate, detection rate, blocking efficiency

### Comportements Observables

**Pour un Humain:**
- ✅ Navigation fluide
- ✅ Accès à toutes les pages
- ✅ Aucun blocage
- ✅ Expérience utilisateur normale

**Pour un Scraper:**
- ❌ Blocage après requêtes rapides
- ❌ Détection User-Agent suspect
- ❌ Challenge JavaScript échoué
- ❌ IP bloquée temporairement

---

## 🎥 Démonstration Vidéo (3-6 minutes)

### Plan Suggéré:

**1. Introduction (30s)**
- Présentation du projet
- Objectifs

**2. Démonstration Utilisateur Légitime (1min)**
- Navigation normale
- Login et accès aux documents
- Expérience fluide

**3. Démonstration Scraper (2min)**
- Lancement du test scraper
- Observation des blocages
- Explication des détections

**4. Explication du Code (1.5-2min)**
- Architecture générale
- Mécanismes clés
- Points techniques importants

**5. Conclusion (30s)**
- Résultats obtenus
- Taux de détection
- Perspectives

---

## 💡 Points Forts du Projet

1. **Multi-couches de protection** - Pas une seule technique mais un ensemble complémentaire
2. **Équilibre UX/Sécurité** - Protection sans gêner utilisateurs légitimes
3. **Automatisation complète** - Tests reproductibles et documentés
4. **Code bien structuré** - Commentaires, fonctions réutilisables
5. **Approche réaliste** - Simule vraies problématiques sécurité Web

---

## 🔄 Améliorations Possibles

- Intégration d'un CAPTCHA visuel
- Machine Learning pour détection comportementale
- Analyse de patterns de navigation
- Honeypot tokens
- Device fingerprinting
- Analyse de timing clavier/souris

---

## 📚 Concepts de Sécurité Illustrés

- **Defense in Depth** - Plusieurs couches de protection
- **Behavioral Analysis** - Détection par comportement
- **Rate Limiting** - Limitation d'accès
- **Challenge-Response** - Vérification interactive
- **Session Management** - Gestion sécurisée des sessions
- **Logging & Monitoring** - Traçabilité des tentatives

---

## ⚠️ Avertissement

Ce projet est à but **éducatif uniquement**. Toutes les expérimentations doivent rester dans un **cadre local et pédagogique** comme spécifié dans les consignes du mini-projet.

---

## 📞 Contact

**Responsable de cours:** Ala Eddine KHARRAT  
**Email:** alaeddinekharrat@gmail.com

---

## 📝 Date de Soumission

**Deadline:** 03/01/2026 à 23h59  
**Statut:** ✅ Complété dans les délais

---

*Ce projet démontre une compréhension approfondie des mécanismes d'attaque par scraping et des techniques de défense modernes utilisées dans les applications Web professionnelles.*
