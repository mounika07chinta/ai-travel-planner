import os
from datetime import date, datetime

from dotenv import load_dotenv
from groq import Groq

from flight_tool import booking_advice
from weather import get_weather_forecast

# Load API keys from the .env file
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def plan_trip(destination, start_date, days, budget, interests, travel_class="Economy"):
    """Gather real data from the tools, then ask the AI to plan around it."""
    days_until_trip = (start_date - date.today()).days

    # Tool 1: live weather   Tool 2: your ML flight price model
    weather = get_weather_forecast(destination)
    flight_advice = booking_advice(days_until_trip, travel_class)

    prompt = f"""
    Create a {days}-day travel itinerary for {destination}, starting on {start_date}.
    Budget: {budget} USD total. Travel class: {travel_class}.
    Interests: {interests}.

    Weather forecast for the next 5 days (from OpenWeather):
    {weather}

    Flight booking advice (from a machine learning model):
    {flight_advice}

    Rules:
    - Start with a short "Flight booking advice" section based on the model output above.
      Copy the model's numbers exactly as given. Do not reinterpret or recalculate them.
      Explain that the model learned general booking-time patterns from Indian domestic
      flight data, so it advises on WHEN to book, not exact fares for this route.
    - The forecast only covers the next 5 days. If the trip starts later than that,
      say the forecast shows current conditions and the traveler should check again closer to the date.
    - Put indoor activities on rainy days and outdoor sights on dry days.
    - Use the budget realistically and give price ranges, not exact made-up prices.

    Include:
    - Flight booking advice
    - A day-by-day plan (morning, afternoon, evening)
    - Recommended local food to try
    - Estimated cost breakdown (flights, stay, food, transport, activities)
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
        max_completion_tokens=4096,
    )
    plan = response.choices[0].message.content
    if response.choices[0].finish_reason == "length":
        plan += "\n\n(Note: the plan was cut short because it reached the length limit.)"
    return weather, flight_advice, plan

def ask_date():
    """Keep asking until the user types a valid date."""
    while True:
        text = input("Trip start date (YYYY-MM-DD)? ")
        try:
            return datetime.strptime(text.strip(), "%Y-%m-%d").date()
        except ValueError:
            print("Please use the format YYYY-MM-DD, for example 2027-01-15")


if __name__ == "__main__":
    print("✈️  AI Travel Planner\n")
    destination = input("Where do you want to go? ")
    start_date = ask_date()
    days = input("How many days? ")
    budget = input("Total budget in USD? ")
    interests = input("Your interests (e.g. food, history, nature)? ")
    travel_class = input("Class (Economy/Business)? ").strip().title()
    if travel_class not in ("Economy", "Business"):
        travel_class = "Economy"

    print("\n⏳ Checking weather, predicting flight prices and planning your trip...\n")
    weather, flight_advice, plan = plan_trip(destination, start_date, days, budget, interests, travel_class)

    print("🌤️  Weather forecast:")
    print(weather)
    print("\n✈️  " + flight_advice)
    print("\n" + "=" * 60 + "\n")
    print(plan)