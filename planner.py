import os
from dotenv import load_dotenv
from groq import Groq

# Load API keys from the .env file
load_dotenv()

# Connect to Groq (the AI model)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def plan_trip(destination, days, budget, interests):
    """Ask the AI to create a day-by-day travel plan."""
    prompt = f"""
    Create a {days}-day travel itinerary for {destination}.
    Budget: {budget} USD total.
    Interests: {interests}.

    Include:
    - A day-by-day plan (morning, afternoon, evening)
    - Recommended local food to try
    - Estimated cost breakdown (stay, food, transport, activities)
    - 3 practical travel tips
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are an expert travel planner. Be specific, practical and budget-aware."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    print("✈️  AI Travel Planner\n")
    destination = input("Where do you want to go? ")
    days = input("How many days? ")
    budget = input("Total budget in USD? ")
    interests = input("Your interests (e.g. food, history, nature)? ")

    print("\n⏳ Planning your trip...\n")
    plan = plan_trip(destination, days, budget, interests)
    print(plan)