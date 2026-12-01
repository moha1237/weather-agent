# 🌤️ Agent IA Météo & Planificateur d'Activités (Multi-Tool Agent)

> Application web conversationnelle autonome développée en Python avec **Streamlit**, **Groq LLM (`gpt-oss-120b`)** et l'API **OpenWeatherMap**, reposant sur une architecture **Multi-Tool Function Calling**.

---

## 1. Description du Projet

Ce projet implémente un **agent conversationnel autonome** capable d'interagir en temps réel avec des API météorologiques externes. Grâce au mécanisme de **Function Calling**, le modèle de langage (LLM) analyse l'intention de l'utilisateur, choisit dynamiquement l'outil approprié (météo actuelle ou prévisions sur 5 jours), affiche les données sous forme visuelle (indicateurs clés, carte GPS, graphique thermique) et recommande **3 activités personnalisées** selon la compagnie et le budget.

---

## 2. Architecture Technique (Stack)

| Composant | Technologie | Rôle |
| :--- | :--- | :--- |
| **Langage** | Python 3.10+ | Logique métier et orchestration |
| **Orchestration IA** | Groq API (`openai/gpt-oss-120b`) | Analyse d'intention, sélection d'outils et synthèse |
| **Données Météo** | OpenWeatherMap REST API | Endpoints `/weather` (temps réel) et `/forecast` (5 jours) |
| **Interface Web** | Streamlit & Pandas | Cartographie GPS interactive (`st.map`) et graphiques |
| **Sécurité** | `python-dotenv` & `.gitignore` | Isolation des clés API sensibles |

---

## 3. Structure du Dépôt GitHub

```text
weather-agent/
├── app.py                               # Code source principal de l'application Web Streamlit
├── requirements.txt                     # Dépendances Python requises
├── readme.txt                           # Guide de déploiement (livrable texte brut)
├── README.md                            # Documentation principale formatée pour GitHub
├── .env.example                         # Modèle de configuration des variables d'environnement
├── .gitignore                           # Exclusion des fichiers sensibles (.env, __pycache__)
├── Rapport_Projet_Agent_Meteo_IA.pdf    # Rapport technique complet du projet
└── Presentation_Agent_Meteo.pptx        # Support de présentation (soutenance)
```

---

## 4. Procédure de Déploiement en Local

### Étape 1 : Cloner le dépôt GitHub
```bash
git clone https://github.com/moha1237/weather-agent.git
cd weather-agent
```

### Étape 2 : Créer et activer un environnement virtuel (recommandé)
```bash
python -m venv venv

# Sous Windows :
venv\Scripts\activate

# Sous Linux / macOS :
source venv/bin/activate
```

### Étape 3 : Installer les dépendances
```bash
pip install -r requirements.txt
```

### Étape 4 : Configurer les clés API
Créez un fichier nommé **`.env`** à la racine du projet (ou copiez `.env.example` en `.env`) et renseignez vos clés personnelles :
```env
GROQ_API_KEY="votre_cle_api_groq"
OPENWEATHER_API_KEY="votre_cle_api_openweathermap"
```

### Étape 5 : Lancer l'application Web
```bash
python -m streamlit run app.py
```
L'application sera accessible localement à l'adresse : **`http://localhost:8501`**

---

## 5. Déploiement en Ligne (Streamlit Community Cloud)

1. Pousser le code source sur votre dépôt GitHub (sans le fichier `.env`).
2. Se connecter sur [share.streamlit.io](https://share.streamlit.io) avec son compte GitHub.
3. Cliquer sur **"New app"**, sélectionner le dépôt `weather-agent`, la branche `main` et le fichier `app.py`.
4. Dans **"Advanced settings > Secrets"**, ajouter les variables `GROQ_API_KEY` et `OPENWEATHER_API_KEY`.
5. Cliquer sur **"Deploy"** pour obtenir une URL publique accessible directement depuis n'importe quel navigateur.
