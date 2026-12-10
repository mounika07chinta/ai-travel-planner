import os
from datetime import date, datetime

from dotenv import load_dotenv
from groq import Groq

from budget import budget_summary, estimate_costs, format_cost_table
from flight_tool import booking_advice
from search_tool import search_places
from weather import get_weather_forecast

# Load API keys from the .env file
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def plan_trip(origin, destination, start_date, days, budget, interests, travel_class="Economy"):
    """Gather real data from the tools, check the budget in Python, then write the plan."""
    budget = int(budget)
    days = int(days)
    days_until_trip = (start_date - date.today()).days

    # Tool 1: weather | Tool 2: ML flight model | Tool 3: web search
    weather = get_weather_forecast(destination)
    flight_advice = booking_advice(days_until_trip, travel_class)
    places = search_places(destination, interests)

    # Budget: the AI estimates, Python calculates
    costs = estimate_costs(client, MODEL, origin, destination, days, travel_class, places)
    total_low, total_high, status = budget_summary(costs, budget)
    cost_table = format_cost_table(costs, total_low, total_high)

    budget_notes = {
        "within": f"The estimated total (${total_low:,} to ${total_high:,}) fits within the ${budget:,} budget.",
        "tight": f"The high estimate (${total_high:,}) is above the ${budget:,} budget, so the trip might go over budget.",
        "over": f"Even the low estimate (${total_low:,}) is above the ${budget:,} budget, so the trip is over budget.",
    }

    prompt = f"""
    Create a {days}-day travel itinerary for {destination}, starting on {start_date}.
    The traveler is flying from {origin}. Budget: {budget} USD total. Travel class: {travel_class}.
    Interests: {interests}.

    Weather forecast for the next 5 days (from OpenWeather):
    {weather}

    Flight booking advice (from a machine learning model):
    {flight_advice}

    Web search results about {destination} (from Tavily):
    {places}

    Cost breakdown (calculated by Python; copy it EXACTLY):
    {cost_table}

    Budget check: {budget_notes[status]}

    Rules:
    - Start with a short "Flight booking advice" section based on the model output above.
      Copy the model's numbers exactly as given. Do not reinterpret or recalculate them.
      Explain that the model learned general booking-time patterns from Indian domestic
      flight data, so it advises on WHEN to book, not exact fares for this route.
    - Only recommend restaurants, hotels and attractions that appear in the web search results.
      After each named place, add its source link in brackets.
      If the results do not cover something, give general advice instead of inventing a name.
    - Describe the weather using only the words in the forecast (do not add snow, sun, etc.).
      The forecast only covers the next 5 days. If the trip starts later, say the forecast
      shows current conditions and the traveler should check again closer to the date.
    - Put indoor activities on rainy days and outdoor sights on dry days.
    - If any trip day is a major public holiday (for example Christmas Day or New Year's Day),
      warn that many museums, shops and restaurants may be closed or have shorter hours.
    - In the cost section, copy the cost table exactly. Do NOT change, recalculate or re-add
      any numbers. Then explain the budget check in your own words. If the trip might go
      over budget, list 3 specific ways to save money (for example a cheaper hotel area,
      fewer paid attractions, or flexible flight dates).
    - Never state opening hours, closing times, or whether a place is open on a certain day
      unless the web search results say so. Instead, tell the traveler to check before visiting.

    Include:
    - Flight booking advice
    - A day-by-day plan (morning, afternoon, evening)
    - Recommended local food to try
    - Estimated cost breakdown (the table above)
    - What to pack based on the weather
    - 3 practical travel tips
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are an expert travel planner. Be specific, practical and budget-aware. Only state facts supported by the data you are given; never invent places or prices."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.5,
        max_completion_tokens=4096,
    )
    plan = response.choices[0].message.content
    if response.choices[0].finish_reason == "length":
        plan += "\n\n(Note: the plan was cut short because it reached the length limit.)"

    return {
        "weather": weather,
        "flight_advice": flight_advice,
        "places": places,
        "costs": costs,
        "total_low": total_low,
        "total_high": total_high,
        "status": status,
        "plan": plan,
    }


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
    origin = input("Flying from (city)? ")
    destination = input("Where do you want to go? ")
    start_date = ask_date()
    days = input("How many days? ")
    budget = input("Total budget in USD? ")
    interests = input("Your interests (e.g. food, history, nature)? ")
    travel_class = input("Class (Economy/Business)? ").strip().title()
    if travel_class not in ("Economy", "Business"):
        travel_class = "Economy"

    print("\n⏳ Working on your trip...\n")
    result = plan_trip(origin, destination, start_date, days, budget, interests, travel_class)

    print(f"💰 Estimated total: ${result['total_low']:,} to ${result['total_high']:,} ({result['status']})")
    print("\n" + "=" * 60 + "\n")
    print(result["plan"])