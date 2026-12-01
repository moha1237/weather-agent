================================================================================
PROJET : AGENT IA MÉTÉO & PLANIFICATEUR D'ACTIVITÉS (MULTI-TOOL AGENT)
================================================================================

1. DESCRIPTION DU PROJET
------------------------
Ce projet implémente un agent conversationnel autonome développé en Python. 
Grâce à l'architecture "Multi-Tool Function Calling", le modèle de langage 
(LLM) interagit en temps réel avec des API météorologiques externes pour analyser 
les conditions actuelles ou les prévisions à 5 jours d'une ville donnée, et 
recommander des activités personnalisées.

2. ARCHITECTURE TECHNIQUE (STACK)
---------------------------------
- Langage          : Python 3.10+
- Orchestration IA : Groq API (Modèle : openai/gpt-oss-120b)
- Données Météo    : OpenWeatherMap REST API (/weather et /forecast)
- Interface Web    : Streamlit & Pandas (Cartographie interactive + Graphiques)
- Sécurité         : Gestion des variables d'environnement via python-dotenv

3. STRUCTURE DU DÉPÔT GITHUB
----------------------------
weather-agent/
├── app.py               # Code source principal de l'application Web Streamlit
├── requirements.txt     # Dépendances Python requises
├── readme.txt           # Guide de déploiement et d'installation (ce fichier)
├── .gitignore           # Exclusion des fichiers sensibles (.env, __pycache__)
└── docs/                # Dossier contenant le Rapport PDF et la Présentation PPTX

4. PROCÉDURE DE DÉPLOIEMENT EN LOCAL
------------------------------------
Étape 1 : Cloner le dépôt GitHub
   git clone https://github.com/VOTRE_UTILISATEUR/weather-agent.git
   cd weather-agent

Étape 2 : Créer et activer un environnement virtuel (recommandé)
   python -m venv venv
   # Sous Windows :
   venv\Scripts\activate
   # Sous Linux / macOS :
   source venv/bin/activate

Étape 3 : Installer les dépendances
   pip install -r requirements.txt

Étape 4 : Configurer les clés API
   Créez un fichier nommé ".env" à la racine du projet et ajoutez vos clés :
   GROQ_API_KEY="votre_cle_api_groq"
   OPENWEATHER_API_KEY="votre_cle_api_openweathermap"

Étape 5 : Lancer l'application Web
   python -m streamlit run app.py

L'application sera accessible localement à l'adresse : http://localhost:8501

5. DÉPLOIEMENT EN LIGNE (STREAMLIT COMMUNITY CLOUD)
---------------------------------------------------
1. Pousser le code source sur un dépôt GitHub public ou privé (sans le fichier .env).
2. Se connecter sur https://share.streamlit.io avec son compte GitHub.
3. Cliquer sur "New app", sélectionner le dépôt, la branche "main" et le fichier "app.py".
4. Dans "Advanced settings > Secrets", coller les clés GROQ_API_KEY et OPENWEATHER_API_KEY.
5. Cliquer sur "Deploy" pour obtenir une URL publique accessible en ligne.
================================================================================