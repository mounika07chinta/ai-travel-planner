import os
from dotenv import load_dotenv
from groq import Groq

from weather import get_weather_forecast

# Load API keys from the .env file
load_dotenv()

# Connect to Groq (the AI model)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def plan_trip(destination, days, budget, interests):
    """Get real weather, then ask the AI to plan around it."""
    weather = get_weather_forecast(destination)

    prompt = f"""
    Create a {days}-day travel itinerary for {destination}.
    Budget: {budget} USD total.
    Interests: {interests}.

    Real weather forecast for {destination} (use this when planning):
    {weather}

    Rules:
    - Put indoor activities (museums, food tours) on rainy days and outdoor sights on dry days.
    - Mention the expected weather at the start of each day.
    - Use the budget realistically, and say when a price is an estimate.

    Include:
    - A day-by-day plan (morning, afternoon, evening)
    - Recommended local food to try
    - Estimated cost breakdown (stay, food, transport, activities)
    - What to pack based on the weather
    - 3 practical travel tips
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are an expert travel planner. Be specific, practical and budget-aware. Never invent exact prices you are unsure of; give ranges instead."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
    )
    return weather, response.choices[0].message.content


if __name__ == "__main__":
    print("✈️  AI Travel Planner\n")
    destination = input("Where do you want to go? ")
    days = input("How many days? ")
    budget = input("Total budget in USD? ")
    interests = input("Your interests (e.g. food, history, nature)? ")

    print("\n⏳ Checking the weather and planning your trip...\n")
    weather, plan = plan_trip(destination, days, budget, interests)

    print("🌤️  Weather forecast:")
    print(weather)
    print("\n" + "=" * 60 + "\n")
    print(plan)