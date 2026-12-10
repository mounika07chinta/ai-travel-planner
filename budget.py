import json
import re

# The cost categories, with readable labels
LABELS = {
    "flights": "Flights (round-trip)",
    "accommodation": "Accommodation",
    "food": "Food & drinks",
    "local_transport": "Local transport",
    "activities": "Activities & entry fees",
    "misc": "Miscellaneous",
}


def estimate_costs(client, model, origin, destination, days, travel_class, places):
    """Ask the AI for cost ESTIMATES as JSON. Python does all the math later."""
    prompt = f"""
    Estimate realistic costs in USD for ONE traveler:
    - {travel_class} round-trip flight from {origin} to {destination}
    - {days} nights of mid-range accommodation in {destination}
    - Food, local transport, activities and miscellaneous costs for {days} days

    You may use price hints from these web search results:
    {places[:3000]}

    Return ONLY a JSON object with these keys, each a [low, high] pair of whole numbers:
    {{"flights": [low, high], "accommodation": [low, high], "food": [low, high],
      "local_transport": [low, high], "activities": [low, high], "misc": [low, high]}}
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a travel cost estimator. Reply with JSON only."},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
        response_format={"type": "json_object"},
        max_completion_tokens=2048,
    )
    text = response.choices[0].message.content or ""

    # Read the JSON. If extra text sneaks in, grab just the {...} part.
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise ValueError("Could not read the cost estimates. Please try again.")
        data = json.loads(match.group())

    costs = {}
    for key in LABELS:
        low, high = data.get(key, [0, 0])
        low, high = int(low), int(high)
        costs[key] = (min(low, high), max(low, high))  # make sure low <= high
    return costs


def budget_summary(costs, budget):
    """Python adds everything up, so the math is always correct."""
    total_low = sum(low for low, high in costs.values())
    total_high = sum(high for low, high in costs.values())

    if total_high <= budget:
        status = "within"
    elif total_low <= budget:
        status = "tight"
    else:
        status = "over"
    return total_low, total_high, status


def format_cost_table(costs, total_low, total_high):
    """Build a markdown table from Python's numbers."""
    lines = ["| Category | Low (USD) | High (USD) |", "|---|---|---|"]
    for key, (low, high) in costs.items():
        lines.append(f"| {LABELS[key]} | ${low:,} | ${high:,} |")
    lines.append(f"| **Total (calculated by Python)** | **${total_low:,}** | **${total_high:,}** |")
    return "\n".join(lines)