# X Post Writer Agent

A CrewAI + Groq agent that generates daily X (Twitter) posts tailored to your personal brand, saves them locally as Markdown, and outputs reference image links for you to manually attach when posting.

---

## What It Does

1. **Reads your brand persona** — extracted from [muhammadadnant.vercel.app](https://muhammadadnant.vercel.app/) (High-Ticket Cybersecurity, Web3 & Systems Contractor).
2. **Plans 3–5 topic ideas** for the day using a Groq-hosted LLM.
3. **Writes X posts** (≤280 characters each) in an engineer-style tone — technical, direct, no fluff.
4. **Fetches reference image links** via Unsplash API and puts them on the first line of each post.
5. **Saves everything** to a dated Markdown file (`posts_YYYY-MM-DD.md`).
6. **You manually** download the image, copy the text, and post to X.

> **No auto-posting.** The agent only generates content and saves it locally. You stay in full control of what gets published.

---

## Architecture

```
Brand Persona (website info)
        │
        ▼
┌─────────────────────────┐
│ Agent 1: Content Planner │  → 3–5 topic ideas
└─────────────────────────┘
        │
        ▼
┌─────────────────────────┐
│ Agent 2: Post Writer     │  → Posts with IMAGE query + TEXT
└─────────────────────────┘
        │
        ▼
┌─────────────────────────┐
│ Local Save + Unsplash    │  → posts_YYYY-MM-DD.md
└─────────────────────────┘
        │
        ▼
   You: download image → post manually
```

---

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- Groq API key — [console.groq.com](https://console.groq.com/)
- Unsplash Access Key (optional, for image links) — [unsplash.com/developers](https://unsplash.com/developers)

---

## Installation

### 1. Install uv

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Create project and add dependencies

```bash
uv init x-agent
cd x-agent

uv add crewai crewai-tools langchain-groq python-dotenv requests
uv add 'crewai[litellm]'
```

### 3. Add your code files

Place `x_writer.py` and `main.py` in the project root.

### 4. Configure environment variables

Create a `.env` file in the project root:

```bash
GROQ_API_KEY=your_groq_api_key_here
UNSPLASH_ACCESS_KEY=your_unsplash_access_key_here
```

> `UNSPLASH_ACCESS_KEY` is optional. Without it, the agent still writes posts but outputs `(no image found)` for the image line.

---

## Usage

### Run once

```bash
uv run main.py
```

After the run completes, you'll see:

```
✅ Saved 4 posts to: posts_2026-12-27.md
```

### Output file format

```markdown
# X Posts — 2026-12-27

## Post 1

IMAGE_LINK: https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=1200

Reentrancy still kills more Solidity contracts than any other bug class.
If your audit doesn't include invariant fuzzing, you're shipping blind.
#Solidity #SmartContracts #Audit

---

## Post 2

IMAGE_LINK: https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=1200

Rust's ownership model prevents entire classes of memory bugs.
But it won't save you from logic errors. That's what formal verification is for.
#Rust #SystemsProgramming #Security
```

### Your workflow

1. Open `posts_YYYY-MM-DD.md`
2. Copy the `IMAGE_LINK` → download the image
3. Copy the post text
4. Post on X with the image attached

---

## Daily Automation

### Option A: GitHub Actions

Create `.github/workflows/daily-posts.yml`:

```yaml
name: Generate Daily X Posts
on:
  schedule:
    - cron: "0 9 * * *"   # 9:00 UTC daily
  workflow_dispatch:

jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - run: uv sync
      - run: uv run main.py
        env:
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
          UNSPLASH_ACCESS_KEY: ${{ secrets.UNSPLASH_ACCESS_KEY }}
      - uses: actions/upload-artifact@v4
        with:
          name: posts
          path: posts_*.md
```

### Option B: Local cron (Linux/macOS)

```bash
crontab -e
# Add:
0 9 * * * cd /path/to/x-agent && uv run main.py
```

### Option C: Windows Task Scheduler

Create a basic task that runs:
```
C:\Users\<you>\.local\bin\uv.exe run main.py
```
with working directory set to your project folder.

---

## Configuration

### Brand persona

Edit `BRAND_PERSONA` in `x_writer.py` to change the voice, services, or tone:

```python
BRAND_PERSONA = """
Identity: High-Ticket Cybersecurity, Web3 & Systems Contractor
Location: India (Remote / Global)
Core Languages: Rust, C#, C++, Python, Solidity
Services: Smart Contract Audits, Sandbox Infrastructure, Endpoint Systems, Threat Modeling
Tech Stack: EVM & Foundry, AST Analysis, Win32 & Systems, Penetration Testing, Zero-Trust
Tone: Technical, pragmatic, low-key. No hype. Short sentences. Engineer-style.
"""
```

### Model selection

Groq models change frequently. **`llama-3.3-70b-versatile` was retired on the free/developer tier (August 16, 2026)** — use the current replacement:

```python
groq_llm = LLM(
    model="groq/openai/gpt-oss-120b",   # Groq's recommended replacement
    temperature=0.7,
    api_key=os.getenv("GROQ_API_KEY"),
)
```

Check [console.groq.com/docs/models](https://console.groq.com/docs/models) for the current model catalog before deploying.

### Post count

Change the number of topic ideas in `plan_task`:

```
"Based on the brand persona, generate 3-5 X post topic ideas for today."
```

---

## Troubleshooting

### `model_not_found` error

```
GroqException - The model `llama-3.3-70b-versatile` does not exist or you do not have access to it.
```

**Cause:** Groq retired that model ID.  
**Fix:** Switch to `groq/openai/gpt-oss-120b` (see [Model selection](#model-selection)).

### `HF_TOKEN` warning

```
Warning: You are sending unauthenticated requests to the HF Hub.
```

**Cause:** CrewAI pulls tokenizers from Hugging Face. This is harmless.  
**Fix (optional):** Set `HF_TOKEN` in `.env` to raise rate limits and speed up downloads.

### Posts exceed 280 characters

LLMs don't reliably follow character limits. Add a validation loop in `main.py` after parsing:

```python
def enforce_limit(text: str, max_len: int = 280) -> str:
    if len(text) <= max_len:
        return text
    from groq import Groq
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    resp = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{
            "role": "user",
            "content": f"Rewrite this X post to be under {max_len} chars, keep the technical hook:\n\n{text}"
        }],
        max_completion_tokens=150,
    )
    return resp.choices[0].message.content.strip()
```

### Unsplash returns no image

Check your `UNSPLASH_ACCESS_KEY` is valid and the search query isn't too niche. The agent falls back to `(no image found for query: ...)` so you can search manually.

### LiteLLM doesn't recognize the model name

Update dependencies:

```bash
uv add --upgrade crewai litellm
uv run main.py
```

---

## Project Structure

```
x-agent/
├── .env                    # Your API keys (never commit)
├── pyproject.toml          # Dependencies (managed by uv)
├── uv.lock                 # Locked versions
├── x_writer.py             # Agents, tasks, crew definition
├── main.py                 # Execution, parsing, local save
├── posts_YYYY-MM-DD.md     # Generated output
└── README.md
```

---

## Tech Stack

| Component | Choice | Why |
|---|---|---|
| Agent framework | CrewAI | Native multi-agent orchestration, sequential process fits content generation |
| LLM | Groq (`openai/gpt-oss-120b`) | Fast inference, free tier available |
| Package manager | uv | Fast, reproducible environments |
| Image source | Unsplash API | Free, real photo URLs |
| Output | Markdown file | Human-readable, easy to copy/paste |

---

## License

MIT

---

## Notes

- **No auto-posting.** X tightened automation rules in 2026 — programmatic replies require prior written approval, and write endpoints have billing/rate restrictions. This agent deliberately stops at "generate + save" so you keep full control.
- **Review before posting.** Always read the generated posts before publishing — LLMs can hallucinate technical details.
- **Image links** point to Unsplash. Download the image before posting so the link doesn't expire or change.
- **Model IDs change.** Groq regularly deactivates model IDs. Check the [official model catalog](https://console.groq.com/docs/models) before deploying.