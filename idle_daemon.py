import time
import requests
import database
import ollama

def fetch_top_hackernews_story():
    """Fetches the current top story on HackerNews to learn from."""
    try:
        top_stories_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
        top_ids = requests.get(top_stories_url).json()
        
        if top_ids:
            story_url = f"https://hacker-news.firebaseio.com/v0/item/{top_ids[0]}.json"
            story = requests.get(story_url).json()
            return story.get('title'), story.get('url')
        return None, None
    except:
        return None, None

def run_idle_learning_cycle():
    """Reads a tech article, summarizes it, and embeds it into ChromaDB."""
    print("[DAEMON] Initiating Subconscious Learning Cycle...")
    title, url = fetch_top_hackernews_story()
    
    if not url:
        print("[DAEMON] No URL found. Sleeping.")
        return

    print(f"[DAEMON] Learning from: {title} ({url})")
    
    # We simulate a "deep read" since the full scraper tool is in app.py
    # We will just ask the model to analyze the title and URL concept
    prompt = f"Write a brief technological summary of the concept behind this trending tech news: '{title}'. What should an AI know about this?"
    
    try:
        response = ollama.chat(
            model='friday-custom',
            messages=[{'role': 'user', 'content': prompt}]
        )
        
        learning_content = response['message']['content']
        database.store_learning(topic=title, details=learning_content)
        print(f"[DAEMON] Successfully learned and embedded topic: {title}")
    except Exception as e:
        print(f"[DAEMON] Learning cycle failed: {e}")

if __name__ == "__main__":
    # In a real daemon, this would loop while checking system idle time.
    # For now, it runs a single cycle when called.
    run_idle_learning_cycle()
