import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
from langchain_core.tools import tool

@tool
def search_tool(query: str) -> str:
    """Search the web for information using DuckDuckGo."""
    try:
        results = DDGS().text(query, max_results=5)
        return "\n".join([f"{r['title']}: {r['href']}\n{r['body']}" for r in results])
    except Exception as e:
        return f"Search failed: {str(e)}"

@tool
def scrape_website(url: str) -> str:
    """Scrape the text content from a given website URL. 
    Use this to read specific pages found via search."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        
        # Strip structural clutter
        for script in soup(["script", "style", "nav", "footer", "iframe"]):
            script.extract()
            
        text = soup.get_text(separator=' ', strip=True)
        # Hard truncate to prevent context overflow in small models
        return text[:8000] 
    except Exception as e:
        return f"Error scraping {url}: {str(e)}"

RESEARCHER_TOOLS = [search_tool, scrape_website]
