# 🌤️ Agent IA Météo & Recommandation d'Activités

Un agent intelligent développé en Python permettant de recommander des activités personnalisées en fonction des conditions météorologiques en temps réel ou des prévisions sur 5 jours, grâce à l'architecture **Multi-Tool Function Calling**.

## 🎯 Fonctionnalités Principales
- **Architecture Multi-Tool (Function Calling)** : Le modèle de langage décide automatiquement s'il doit interroger la météo actuelle (`get_current_weather`) ou les prévisions sur 5 jours (`get_weather_forecast`).
- **Interface Conversationnelle avec Mémoire** : Gestion complète de l'historique des échanges via `st.session_state`.
- **Visualisation Géographique & Graphique** : Affichage d'une carte GPS interactive (`st.map`) et d'une courbe d'évolution des températures (`st.line_chart`).
- **Personnalisation Dynamique** : Adaptation des recommandations selon le profil de sortie (famille, amis, couple, seul) et le budget.
- **Transparence IA** : Visualisation des appels d'outils et des réponses JSON brutes dans l'interface pour le débogage et l'analyse.

## 🛠️ Stack Technique
- **Langage** : Python 3.10+
- **LLM & Inférence** : Groq API (`openai/gpt-oss-120b`)
- **Données Météorologiques** : OpenWeatherMap REST API
- **Interface Web** : Streamlit & Pandas

## 🚀 Installation et Lancement

1. **Installer les dépendances :**
   ```bash
   pip install -r requirements.txt