from pathlib import Path

import joblib
import pandas as pd

# Load the trained model once, when this file is imported
MODEL_PATH = Path(__file__).parent / "models" / "flight_price_model.joblib"
model = joblib.load(MODEL_PATH)

AIRLINES = {
    "Economy": ["Vistara", "Air_India", "Indigo", "GO_FIRST", "AirAsia", "SpiceJet"],
    "Business": ["Vistara", "Air_India"],  # only these sell Business in the data
}


def _average_price(days_left, travel_class):
    """Predict the average price across airlines for a typical route."""
    rows = [
        {
            "airline": airline,
            "source_city": "Delhi",
            "departure_time": "Morning",
            "stops": "zero",
            "arrival_time": "Afternoon",
            "destination_city": "Mumbai",
            "class": travel_class,
            "duration": 2.25,
            "days_left": days_left,
        }
        for airline in AIRLINES[travel_class]
    ]
    return model.predict(pd.DataFrame(rows)).mean()


def _describe(percent):
    """Turn a percent difference into clear, unambiguous words."""
    if abs(percent) < 3:
        return "about the same price"
    if percent > 0:
        return f"about {percent:.0f}% MORE expensive (about {1 + percent / 100:.1f}x the price)"
    return f"about {abs(percent):.0f}% cheaper"


def booking_advice(days_left, travel_class="Economy"):
    """Use the ML model to advise whether to book flights now or wait."""
    if days_left < 1:
        return "The trip date is today or has already passed, so there is no booking advice."

    if travel_class not in AIRLINES:
        travel_class = "Economy"

    # The model only learned 1-49 days before departure, so stay in that range
    d = min(days_left, 49)
    early_price = _average_price(45, travel_class)
    price_now = _average_price(d, travel_class)
    compare_line = f"- Compared with booking 45 days ahead, booking now is {_describe((price_now / early_price - 1) * 100)}.\n"

    # How much would the price change if the traveler waits?
    wait_days = min(7, d - 1)  # can't wait past the day before departure
    if wait_days > 0:
        price_later = _average_price(d - wait_days, travel_class)
        change_if_wait = (price_later / price_now - 1) * 100
    else:
        change_if_wait = 0

    if days_left > 49:
        advice = "You are booking early, which is when prices are lowest. Booking in the next few weeks is ideal."
    elif wait_days > 0 and change_if_wait > 5:
        advice = f"Book now. Waiting {wait_days} more day(s) is predicted to raise the price by about {change_if_wait:.0f}%."
    elif wait_days == 0:
        advice = "The flight is tomorrow, so book immediately if you still need a ticket."
    else:
        advice = "Prices are fairly stable right now, so there is no rush, but avoid the last 2 weeks."

    return (
        "Flight price model (Gradient Boosting, R² 0.977, trained on 300k bookings):\n"
        f"- Trip is {days_left} day{'s' if days_left != 1 else ''} away ({travel_class}).\n"
        f"{compare_line}"
        f"- Advice: {advice}"
    )


if __name__ == "__main__":
    for days in [60, 30, 14, 5, 1]:
        print(booking_advice(days))
        print()