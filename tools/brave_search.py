import os
import requests
from agents import function_tool
from dotenv import load_dotenv

load_dotenv()


@function_tool
def web_search(query: str) -> str:
    """Search the web using Brave Search API for security advisories, CVEs, and best practices."""
    api_key = os.getenv("BRAVE_API_KEY")
    if not api_key:
        return "ERROR: BRAVE_API_KEY not set in environment."

    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "X-Subscription-Token": api_key,
    }

    params = {"q": query, "count": 5}

    try:
        response = requests.get(
            "https://api.search.brave.com/res/v1/web/search",
            headers=headers,
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        results = data.get("web", {}).get("results", [])
        if not results:
            return "No results found."

        formatted = []
        for r in results:
            title = r.get("title", "No title")
            snippet = r.get("description", "No description")
            url = r.get("url", "")
            formatted.append(f"Title: {title}\nSnippet: {snippet}\nURL: {url}")

        return "\n--\n".join(formatted)

    except requests.exceptions.RequestException as e:
        return f"ERROR during web search: {str(e)}"
