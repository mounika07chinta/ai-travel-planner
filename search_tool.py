import os

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()
client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def search_places(destination, interests):
    """Search the web for real restaurants, attractions and hotels."""
    queries = [
        f"best affordable restaurants in {destination} for {interests}",
        f"top attractions in {destination} for {interests}",
        f"best mid-range hotels in {destination} central location",
    ]

    sections = []
    for query in queries:
        try:
            response = client.search(query=query, max_results=4)
        except Exception:
            sections.append(f"## {query}\n(Search unavailable right now.)")
            continue

        lines = [f"## {query}"]
        for result in response.get("results", []):
            # Remove '#' symbols and extra line breaks, then keep it short
            snippet = " ".join(result.get("content", "").replace("#", " ").split())[:300]
            lines.append(f"- {result['title']} ({result['url']}): {snippet}")
        sections.append("\n".join(lines))

    return "\n\n".join(sections)


if __name__ == "__main__":
    print(search_places("Paris", "food, art"))