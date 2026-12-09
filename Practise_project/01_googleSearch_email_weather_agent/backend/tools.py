import requests
import smtplib
import os

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_tavily import TavilySearch

# Load environment variables
load_dotenv()


TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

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


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """
    Send an email using SMTP.

    Args:
        to: Receiver email address.
        subject: Email subject.
        body: Email body content.
    """

    # 1. Create email message
    message = MIMEMultipart()

    message["From"] = SENDER_EMAIL
    message["To"] = to
    message["Subject"] = subject

    # 2. Attach email body
    message.attach(MIMEText(body, "plain"))

    try:
        # 3. Connect to SMTP server
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        # 4. Establish secure TLS connection
        server.starttls()

        # 5. Authenticate with email credentials
        server.login(SENDER_EMAIL, SENDER_PASSWORD)

        # 6. Convert message into raw string
        email_content = message.as_string()

        # 7. Send email
        server.sendmail(SENDER_EMAIL, to, email_content)

        # 8. Close SMTP connection
        server.quit()

        return f"Email successfully sent to {to}"

    except Exception as e:
        return f"Failed to send email: {str(e)}"


# Register all available tools
ALL_TOOLS = [web_search, weather_tool, send_email]
