import json
import os
import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# 1. Configuration de la page Streamlit
st.set_page_config(
    page_title="Agent Météo IA",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 2. Style CSS personnalisé pour une interface moderne et épurée
st.markdown(
    """
    <style>
    /* Fond général et typographie */
    .stApp {
        background-color: #f8fafc;
    }

    /* Nouvelle bannière d'en-tête (Identique à votre image) */
    .hero-banner {
        background: linear-gradient(120deg, #0f172a 0%, #1e3a8a 55%, #0284c7 100%);
        padding: 2rem 2.2rem;
        border-radius: 20px;
        color: #ffffff;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.2);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(6px);
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        color: #7dd3fc;
        margin-bottom: 0.6rem;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    .hero-banner h1 {
        color: #ffffff !important;
        margin: 0;
        font-size: 2.1rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    .hero-banner p {
        color: #cbd5e1;
        margin: 0.5rem 0 0 0;
        font-size: 1rem;
        max-width: 750px;
    }

    /* Style des cartes métriques (Température, Humidité, Vent...) */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 1rem 1.2rem;
        border-radius: 12px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
    }

    /* Style des messages de chat */
    div[data-testid="stChatMessage"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
    }

    /* Amélioration de la barre latérale */
    section[data-testid="stSidebar"] {
        background-color: #f1f5f9;
        border-right: 1px solid #e2e8f0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# 3. Chargement et vérification des clés API
load_dotenv(override=True)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

if not GROQ_API_KEY or not OPENWEATHER_API_KEY:
    st.error("⚠️ Clés API manquantes : Vérifiez `GROQ_API_KEY` et `OPENWEATHER_API_KEY` dans votre fichier `.env`.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)


# 4. Définition des outils (Multi-Tool Architecture)
def get_current_weather(city: str) -> dict:
    """Récupère la météo actuelle et les coordonnées GPS d'une ville."""
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric", "lang": "fr"}
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return {
            "type": "current",
            "ville": data["name"],
            "pays": data["sys"].get("country", ""),
            "lat": data["coord"]["lat"],
            "lon": data["coord"]["lon"],
            "temperature_c": round(data["main"]["temp"], 1),
            "ressenti_c": round(data["main"]["feels_like"], 1),
            "conditions": data["weather"][0]["description"].capitalize(),
            "humidite_pct": data["main"]["humidity"],
            "vent_kmh": round(data["wind"]["speed"] * 3.6, 1),
        }
    except requests.exceptions.HTTPError:
        return {"erreur": f"Impossible de trouver la météo actuelle pour '{city}'."}
    except Exception as e:
        return {"erreur": f"Erreur technique : {str(e)}"}


def get_weather_forecast(city: str) -> dict:
    """Récupère les prévisions météo sur 5 jours pour une ville."""
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric", "lang": "fr"}
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        previsions = []
        for item in data["list"][::8]:
            previsions.append({
                "date": item["dt_txt"].split(" ")[0],
                "temp_c": round(item["main"]["temp"], 1),
                "conditions": item["weather"][0]["description"].capitalize(),
                "vent_kmh": round(item["wind"]["speed"] * 3.6, 1),
            })

        chart_data = [
            {"Date/Heure": item["dt_txt"][5:16], "Température (°C)": item["main"]["temp"]}
            for item in data["list"][:16]
        ]

        return {
            "type": "forecast",
            "ville": data["city"]["name"],
            "pays": data["city"]["country"],
            "lat": data["city"]["coord"]["lat"],
            "lon": data["city"]["coord"]["lon"],
            "previsions_5_jours": previsions,
            "chart_data": chart_data,
        }
    except requests.exceptions.HTTPError:
        return {"erreur": f"Impossible de récupérer les prévisions pour '{city}'."}
    except Exception as e:
        return {"erreur": f"Erreur technique : {str(e)}"}


# 5. Déclaration des schémas JSON pour le Function Calling
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Récupère la météo actuelle en temps réel pour une ville donnée.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "Nom de la ville (ex: Larache, Tanger, Rabat)"}
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather_forecast",
            "description": "Récupère les prévisions météo sur les 5 prochains jours.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "Nom de la ville (ex: Larache, Tanger, Paris)"}
                },
                "required": ["city"],
            },
        },
    },
]


# 6. Orchestration de l'agent IA
def run_agent(chat_history: list, compagnie: str, budget: str):
    system_prompt = (
        "Tu es un assistant intelligent et chaleureux spécialisé dans la recommandation d'activités selon la météo. "
        f"PRÉFÉRENCES DE L'UTILISATEUR : Compagnie = '{compagnie}', Budget = '{budget}'. Adapte tes suggestions à ces critères. "
        "RÈGLES D'OUTILS : "
        "1. Si l'utilisateur demande la météo actuelle ou quoi faire aujourd'hui dans une ville, appelle 'get_current_weather'. "
        "2. S'il parle de ce week-end, des prochains jours ou de prévisions, appelle 'get_weather_forecast'. "
        "FORMAT DE RÉPONSE OBLIGATOIRE (SUIS CE MODÈLE EXACTEMENT, SANS AUCUN TABLEAU) :\n\n"
        "### 🎯 Recommandations de l'Agent\n\n"
        "**Météo actuelle à [Nom de la Ville] ([Pays]) :** (ou **Prévisions météo à [Nom de la Ville] ([Pays]) :**)\n"
        "- 🌡️ Température : [X] °C (ressenti [Y] °C)\n"
        "- ☀️ Conditions : [Description météo]\n"
        "- 💧 Humidité : [Z] %\n"
        "- 🌬️ Vent : [W] km/h\n\n"
        "[Une phrase résumant l'ambiance générale du temps.]\n\n"
        "### 3 activités à faire à [Nom de la Ville] aujourd'hui ☀️\n\n"
        "- **[Titre de l'activité 1] [Emoji]**\n"
        "  [Description détaillée et engageante de 2 à 3 phrases.]\n"
        "- **[Titre de l'activité 2] [Emoji]**\n"
        "  [Description détaillée et engageante de 2 à 3 phrases.]\n"
        "- **[Titre de l'activité 3] [Emoji]**\n"
        "  [Description détaillée et engageante de 2 à 3 phrases.]\n\n"
        "RÈGLE STRICTE : N'utilise jamais de tableaux Markdown (|)."
    )

    api_messages = [{"role": "system", "content": system_prompt}] + [
        {"role": m["role"], "content": m["content"]} for m in chat_history
    ]

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=api_messages,
        tools=tools,
        tool_choice="auto",
    )

    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls
    tool_outputs = []

    if tool_calls:
        api_messages.append(response_message)

        for tool_call in tool_calls:
            func_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            city_name = args.get("city")

            if func_name == "get_current_weather":
                result = get_current_weather(city=city_name)
            elif func_name == "get_weather_forecast":
                result = get_weather_forecast(city=city_name)
            else:
                result = {"erreur": "Outil inconnu"}

            tool_outputs.append({"tool": func_name, "args": args, "result": result})

            llm_payload = {k: v for k, v in result.items() if k != "chart_data"}

            api_messages.append(
                {
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": func_name,
                    "content": json.dumps(llm_payload, ensure_ascii=False),
                }
            )

        final_response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=api_messages,
        )
        return final_response.choices[0].message.content, tool_outputs

    return response_message.content, []


# 7. Initialisation de la mémoire de session
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Bonjour ! 👋 Je suis votre **Agent Météo IA**. Indiquez-moi une ville (ex: *Larache*, *Tanger*, *Rabat*) et je vous proposerai des activités sur mesure selon la météo !",
            "tool_outputs": [],
        }
    ]

# 8. Barre latérale
with st.sidebar:
    st.header("🎛️ Personnalisation")
    compagnie = st.selectbox("Avec qui sortez-vous ?", ["Seul(e)", "En famille / Enfants", "Entre amis", "En couple"])
    budget = st.selectbox("Budget souhaité :", ["Gratuit / Économique", "Moyen", "Peu importe"])

    st.divider()
    st.header("💡 Exemples rapides")
    exemples = [
        "Que faire aujourd'hui à Larache ?",
        "Prévisions météo ce week-end à Tanger",
        "Idées de sortie à Rabat aujourd'hui",
    ]
    for ex in exemples:
        if st.button(f"📍 {ex}", use_container_width=True):
            st.session_state["quick_prompt"] = ex

    st.divider()
    if st.button("🗑️ Nouvelle conversation", use_container_width=True):
        st.session_state.messages = [st.session_state.messages[0]]
        st.rerun()

    st.caption("⚙️ **Architecture :** Groq LLM • Function Calling • OpenWeatherMap")

# 9. Bannière supérieure (Nouveau style) et Zone Principale
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-badge">● SYSTÈME ACTIF • DONNÉES MÉTÉO EN TEMPS RÉEL</div>
        <h1>🌤️ Agent Météo & Planificateur d'Activités</h1>
        <p>Assistant intelligent doté d'une architecture <b>Multi-Tool Function Calling</b>, cartographie interactive et recommandations personnalisées.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        for output in msg.get("tool_outputs", []):
            res = output["result"]
            if "erreur" in res:
                st.error(res["erreur"])
            elif res.get("type") == "current":
                st.markdown(f"#### 📍 Météo actuelle à {res['ville']} ({res['pays']})")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("🌡️ Température", f"{res['temperature_c']} °C", f"Ressenti {res['ressenti_c']} °C")
                c2.metric("☀️ Conditions", res["conditions"])
                c3.metric("💧 Humidité", f"{res['humidite_pct']} %")
                c4.metric("🌬️ Vent", f"{res['vent_kmh']} km/h")

                st.write("")
                map_df = pd.DataFrame({"lat": [res["lat"]], "lon": [res["lon"]]})
                st.map(map_df, zoom=11, height=200)
                st.divider()

            elif res.get("type") == "forecast":
                st.markdown(f"#### 📅 Prévisions sur 5 jours à {res['ville']} ({res['pays']})")
                cols = st.columns(len(res["previsions_5_jours"]))
                for col, prev in zip(cols, res["previsions_5_jours"]):
                    col.metric(prev["date"][5:], f"{prev['temp_c']} °C", prev["conditions"])

                if res.get("chart_data"):
                    st.write("")
                    df_chart = pd.DataFrame(res["chart_data"]).set_index("Date/Heure")
                    st.line_chart(df_chart, height=220)
                st.divider()

            with st.expander(f"🛠️ Coulisses IA : Appel de `{output['tool']}` (JSON)"):
                st.json({"fonction_appelée": output["tool"], "arguments": output["args"], "réponse_api": {k: v for k, v in res.items() if k != "chart_data"}})

        st.markdown(msg["content"])

# 10. Zone de saisie
prompt = st.chat_input("Écrivez votre demande ici (ex: Que faire aujourd'hui à Larache ?)...")
if "quick_prompt" in st.session_state:
    prompt = st.session_state.pop("quick_prompt")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Interrogation de la météo et préparation de vos activités..."):
            reply, outputs = run_agent(st.session_state.messages, compagnie, budget)
            st.session_state.messages.append({"role": "assistant", "content": reply, "tool_outputs": outputs})
            st.rerun()