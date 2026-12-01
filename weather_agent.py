import json
import os
import requests
from dotenv import load_dotenv
from groq import Groq

# 1. Chargement et vérification des clés API
load_dotenv(override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("Erreur : La clé 'GROQ_API_KEY' est introuvable dans le fichier .env.")
if not OPENWEATHER_API_KEY:
    raise ValueError("Erreur : La clé 'OPENWEATHER_API_KEY' est introuvable dans le fichier .env.")

client = Groq(api_key=GROQ_API_KEY)


# 2. Définition de l'outil météo (OpenWeatherMap)
def get_current_weather(city: str) -> str:
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",
        "lang": "fr",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        result = {
            "ville": data["name"],
            "temperature_c": data["main"]["temp"],
            "ressenti_c": data["main"]["feels_like"],
            "conditions": data["weather"][0]["description"],
            "humidite_pct": data["main"]["humidity"],
            "vent_kmh": round(data["wind"]["speed"] * 3.6, 1),
        }
        return json.dumps(result, ensure_ascii=False)
    except requests.exceptions.HTTPError:
        return json.dumps({"erreur": f"Impossible de trouver la météo pour '{city}'."}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"erreur": f"Erreur technique : {str(e)}"}, ensure_ascii=False)


# 3. Déclaration de l'outil pour le Function Calling
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Récupère la météo actuelle pour une ville donnée.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Le nom de la ville (ex: Larache, Tanger, Rabat, Paris)",
                    }
                },
                "required": ["city"],
            },
        },
    }
]


# 4. Orchestration de l'agent IA
def ask_weather_agent(user_prompt: str) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "Tu es un assistant intelligent spécialisé dans la recommandation d'activités selon la météo. "
                "RÈGLE IMPÉRATIVE : Dès qu'une ville est mentionnée, appelle obligatoirement l'outil 'get_current_weather'. "
                "Résume ensuite brièvement la météo actuelle et propose 2 à 3 activités concrètes et adaptées "
                "(extérieur si beau temps, intérieur en cas de pluie, vent fort ou froid/chaleur extrême) en français."
            ),
        },
        {"role": "user", "content": user_prompt},
    ]

    # Premier appel au LLM pour analyser l'intention
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
        tools=tools,
        tool_choice="auto",
    )

    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    # Si le LLM décide d'appeler l'outil météo
    if tool_calls:
        messages.append(response_message)

        for tool_call in tool_calls:
            args = json.loads(tool_call.function.arguments)
            city_name = args.get("city")
            print(f"   -> [Function Calling] Appel de get_current_weather(city='{city_name}')...")

            weather_info = get_current_weather(city=city_name)

            messages.append(
                {
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": "get_current_weather",
                    "content": weather_info,
                }
            )

        # Deuxième appel au LLM avec les données météo réelles
        final_response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
        )
        return final_response.choices[0].message.content

    return response_message.content


# 5. Boucle d'exécution interactive
if __name__ == "__main__":
    print("=== Agent Météo & Recommandation d'Activités (tapez 'quitter' pour sortir) ===\n")
    while True:
        question = input("Vous : ")
        if question.lower() in ["quitter", "exit", "q"]:
            print("Au revoir !")
            break
        if not question.strip():
            continue

        print("\n[Agent] Réflexion en cours...")
        try:
            reponse = ask_weather_agent(question)
            print(f"\nAgent :\n{reponse}\n" + "-" * 60 + "\n")
        except Exception as e:
            print(f"\nUne erreur est survenue : {e}\n")