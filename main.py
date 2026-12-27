# main.py
import os
import re
import requests
from datetime import datetime
from x_writer import crew

def search_unsplash(query: str):
    """Search Unsplash for an image URL. Returns URL or None."""
    key = os.getenv("UNSPLASH_ACCESS_KEY")
    if not key:
        return None
    try:
        resp = requests.get(
            "https://api.unsplash.com/search/photos",
            params={"query": query, "per_page": 1},
            headers={"Authorization": f"Client-ID {key}"},
            timeout=10,
        )
        data = resp.json()
        results = data.get("results", [])
        if results:
            return results[0]["urls"]["regular"]
    except Exception:
        pass
    return None

def parse_posts(raw: str):
    """Parse POST/IMAGE/TEXT blocks from LLM output."""
    posts = []
    blocks = re.split(r"POST\s+\d+\s*:", raw)
    for block in blocks[1:]:
        image_match = re.search(r"IMAGE:\s*(.+)", block)
        text_match = re.search(r"TEXT:\s*(.+)", block, re.DOTALL)
        if text_match:
            text = text_match.group(1).strip()
            # Clean up trailing POST markers if any
            text = re.split(r"\nPOST\s+\d+", text)[0].strip()
            image_query = image_match.group(1).strip() if image_match else None
            posts.append({"text": text, "image_query": image_query})
    return posts

def save_posts(posts):
    """Save posts to a local markdown file with image links on first line."""
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"posts_{date_str}.md"
    
    lines = [f"# X Posts — {date_str}\n"]
    
    for i, post in enumerate(posts, 1):
        image_url = None
        if post["image_query"]:
            image_url = search_unsplash(post["image_query"])
        
        lines.append(f"\n## Post {i}\n")
        # First line: image link (for you to download)
        if image_url:
            lines.append(f"IMAGE_LINK: {image_url}\n")
        else:
            lines.append(f"IMAGE_LINK: (no image found for query: {post['image_query']})\n")
        lines.append(f"\n{post['text']}\n")
        lines.append(f"\n---\n")
    
    with open(filename, "w", encoding="utf-8") as f:
        f.writelines(lines)
    
    return filename

if __name__ == "__main__":
    result = crew.kickoff()
    raw = str(result)
    posts = parse_posts(raw)
    filename = save_posts(posts)
    print(f"\n✅ Saved {len(posts)} posts to: {filename}")