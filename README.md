# ✈️ AI Travel Planner — Multi-Tool AI Agent with ML Flight-Price Prediction

**🌐 Live demo:** [mounika-ai-travel-planner.streamlit.app](https://mounika-ai-travel-planner.streamlit.app)

An AI travel planner that combines a **large language model** with **three real data tools** — live weather, a **machine learning model I trained** on 300,000 flight bookings, and web search — to create grounded, budget-aware trip itineraries.

![App form](images/app-form.jpeg)

---

## ✨ Features

- 🗺️ **Day-by-day itinerary** that plans indoor activities on rainy days and outdoor sights on dry days
- ✈️ **"Book now or wait?" advice** from a Gradient Boosting model (R² = 0.977) that learned how flight prices change as departure approaches
- 🌤️ **Live 5-day weather forecast** from the OpenWeather API
- 🔎 **Grounded recommendations** — restaurants, hotels and attractions come from real web search results (Tavily), each with a source link
- 💰 **Python-calculated budget check** — the LLM estimates each cost category, and Python does all the math
- 🎄 **Holiday awareness** — warns when trip days fall on major public holidays

![Budget check](images/budget-check.jpeg)

---

## 🏗️ How It Works

```mermaid
flowchart LR
    U[User input] --> W[Weather tool<br/>OpenWeather API]
    U --> F[Flight tool<br/>ML model]
    U --> S[Search tool<br/>Tavily API]
    S --> C[Cost estimator<br/>LLM → JSON]
    C --> P[Python budget check]
    W --> L[LLM planner<br/>Groq]
    F --> L
    S --> L
    P --> L
    L --> A[Streamlit app]
```

1. The app collects the trip details (origin, destination, dates, budget, interests, class).
2. Three tools gather real data: weather forecast, ML booking advice and web search results.
3. The LLM returns cost estimates as **structured JSON**; **Python** adds them up and checks the budget.
4. The LLM writes the final plan using only the data it was given, following grounding rules.

![Trip plan](images/trip-plan.jpeg)

---

## 🤖 Machine Learning Model

Trained on the [Flight Price Prediction dataset](https://www.kaggle.com/datasets/shubhambathwal/flight-price-prediction) (300,153 bookings).

| Model | MAE (INR) | R² |
|---|---|---|
| Baseline (average price) | 19,769 | 0.000 |
| Linear Regression | 4,553 | 0.911 |
| **Gradient Boosting** ✅ | **1,984** | **0.977** |

**Key finding from EDA:** Economy prices stay around ₹5,000 when booked 20+ days ahead, then rise sharply in the last ~15 days — booking 1 day before costs about 3× more.

📓 See [`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb) and [`notebooks/02_model.ipynb`](notebooks/02_model.ipynb).

---

## 🧠 Engineering Decisions & Lessons Learned

While testing the agent, I found and fixed several common LLM problems:

| Problem found | Fix |
|---|---|
| LLM invented restaurants and prices | **Grounding:** only recommend places from web search results, with source links |
| LLM misread the ML model's output | Made the tool output unambiguous ("110% MORE expensive (2.1x the price)") and told the model to copy numbers exactly |
| LLM added up costs incorrectly | LLM returns **JSON estimates**; **Python calculates totals** and the budget status |
| LLM described weather that wasn't forecast (e.g., "snowy") | Rule: describe weather only with words from the forecast |
| Plans were cut off | Raised the output limit and added detection of truncated responses |
| Invented opening hours | Rule: never state opening hours unless the sources say so |

---

## 🛠️ Tech Stack

**Python** · **Streamlit** · **scikit-learn** (Gradient Boosting) · **pandas** · **Groq LLM API** · **OpenWeather API** · **Tavily Search API** · **Jupyter** · **Streamlit Community Cloud**

---

## 📁 Project Structure

```
ai-travel-planner/
├── app.py              # Streamlit web app
├── planner.py          # Main agent: gathers tool data and writes the plan
├── weather.py          # Tool 1: OpenWeather forecast
├── flight_tool.py      # Tool 2: ML flight-price booking advice
├── search_tool.py      # Tool 3: Tavily web search
├── budget.py           # LLM cost estimates (JSON) + Python budget math
├── models/
│   └── flight_price_model.joblib
├── notebooks/
│   ├── 01_eda.ipynb    # Exploratory data analysis
│   └── 02_model.ipynb  # Model training and comparison
├── images/             # README screenshots
├── requirements.txt
└── .env.example
```

---

## 🚀 Run Locally

```bash
git clone https://github.com/mounika07chinta/ai-travel-planner.git
cd ai-travel-planner
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your free API keys from [Groq](https://console.groq.com), [OpenWeather](https://openweathermap.org/api) and [Tavily](https://tavily.com). Then run:

```bash
streamlit run app.py
```

To retrain the model, download `Clean_Dataset.csv` from Kaggle into a `data/` folder and run the notebooks.

---

## ⚠️ Limitations

- The flight model was trained on **Indian domestic flights**, so it advises on **when** to book (a general pattern), not exact fares for other routes.
- The weather forecast only covers the **next 5 days**.
- Cost figures are **LLM estimates** — only the totals are computed in code.
- The LLM can still make small factual slips (e.g., describing a hotel's neighborhood incorrectly), so always verify bookings with official sources.

## 🔮 Future Improvements

- Train the price model on international flight data
- Use real-time flight and hotel price APIs
- Add a map of recommended places
- Add automated tests and an evaluation set for plan quality

---

## 🙏 Credits

- Inspired by [TravelBrain](https://github.com/KalyanM45/TravelBrain-Multi-Agent-AI-Travel-Planner) from [AI-Project-Gallery](https://github.com/KalyanM45/AI-Project-Gallery) — this project is an independent build that adds an ML price model, grounding and a Python budget check.
- Dataset: [Flight Price Prediction](https://www.kaggle.com/datasets/shubhambathwal/flight-price-prediction) by Shubham Bathwal on Kaggle.

## 📄 License

MIT

---

**Built by Mounika Chinta** · [GitHub](https://github.com/mounika07chinta)