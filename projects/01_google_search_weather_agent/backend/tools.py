import os
import requests

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_tavily import TavilySearch

# Load environment variables
load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("Missing TAVILY_API_KEY")

if not WEATHER_API_KEY:
    raise ValueError("Missing WEATHER_API_KEY")


# Initialize Tavily search
tavily_search = TavilySearch(
    max_results=5,
    topic="general",
    search_depth="basic",
    include_answer=True,
)


@tool
def web_search(query: str) -> str:
    """Search the internet for current, recent, or up-to-date information.

    Args:
        query: The search query.

    Returns:
        Relevant search results from Tavily.
    """
    print("[Web Search Tool Called]")

    results = tavily_search.invoke(query)

    return str(results)


@tool
def weather_tool(city: str) -> str:
    """Get the current weather information for a given city.

    Args:
        city: The name of the city.

    Returns:
        Current temperature, feels-like temperature, humidity,
        and weather conditions.
    """
    print("[Weather Tool Called]")

    api_url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": WEATHER_API_KEY,
        "units": "metric",
    }

    try:
        response = requests.get(
            api_url,
            params=params,
            timeout=10,
        )

        response.raise_for_status()

        data = response.json()

        temperature = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        weather = data["weather"][0]["description"]

        return (
            f"Current weather in {data['name']}:\n"
            f"Temperature: {temperature}°C\n"
            f"Feels like: {feels_like}°C\n"
            f"Humidity: {humidity}%\n"
            f"Conditions: {weather.capitalize()}"
        )

    except requests.exceptions.HTTPError as e:
        if response.status_code == 404:
            return f"City '{city}' not found."

        if response.status_code == 401:
            return "Invalid or unauthorized Weather API key."

        print(f"[Weather API Error] {e}")
        return "Unable to retrieve weather information."

    except requests.exceptions.Timeout:
        return "Weather API request timed out. Please try again."

    except requests.exceptions.RequestException as e:
        print(f"[Weather API Error] {e}")
        return "Unable to connect to the weather service."

    except (KeyError, IndexError, ValueError) as e:
        print(f"[Weather Data Error] {e}")
        return "Unable to process weather information."


# Register all available tools
ALL_TOOLS = [
    web_search,
    weather_tool,
]
