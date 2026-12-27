# x_writer.py
import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

load_dotenv()

# Groq LLM (CrewAI official documentation recommends LiteLLM path)
groq_llm = LLM(
    model="groq/openai/gpt-oss-120b",
    temperature=0.7,
    api_key=os.getenv("GROQ_API_KEY"),
)

# Your brand persona (extracted from website)
BRAND_PERSONA = """
Identity: High-Ticket Cybersecurity, Web3 & Systems Contractor
Location: India (Remote / Global)
Core Languages: Rust, C#, C++, Python, Solidity
Services: Smart Contract Audits, Sandbox Infrastructure, Endpoint Systems, Threat Modeling
Tech Stack: EVM & Foundry, AST Analysis, Win32 & Systems, Penetration Testing, Zero-Trust
Tone: Technical, pragmatic, low-key. No hype. Short sentences. Engineer-style.
"""

planner = Agent(
    role="X Content Planner",
    goal="Generate 3-5 relevant topic ideas for X posts based on the brand persona",
    backstory=(
        f"You are a content strategist for this brand:\n{BRAND_PERSONA}\n"
        "You identify topics that resonate with technical audiences: security engineers, "
        "Web3 developers, and systems programmers. Topics should be specific, "
        "actionable, and tied to the contractor's service areas."
    ),
    llm=groq_llm,
    verbose=True,
    allow_delegation=False,
)

writer = Agent(
    role="X Post Writer",
    goal="Write publish-ready X posts under 280 characters, with an image link on the first line",
    backstory=(
        f"You write X posts for this brand:\n{BRAND_PERSONA}\n"
        "Every post must have: a strong technical hook, one clear insight or takeaway, "
        "and optionally a soft call-to-action. No emojis. No marketing fluff. "
        "Strictly under 280 characters (excluding the image link line)."
    ),
    llm=groq_llm,
    verbose=True,
    allow_delegation=False,
)

plan_task = Task(
    description=(
        "Based on the brand persona, generate 3-5 X post topic ideas for today.\n"
        "Each topic should be:\n"
        "- Specific to cybersecurity, Web3, or systems programming\n"
        "- Tied to the contractor's service areas\n"
        "- Timely or evergreen\n\n"
        "Output format:\n"
        "TOPIC 1: <title + one-line angle>\n"
        "TOPIC 2: <title + one-line angle>\n"
        "..."
    ),
    expected_output="3-5 topic ideas with titles and angles.",
    agent=planner,
)

write_task = Task(
    description=(
        "Using the topics from the previous task, write one X post per topic.\n\n"
        "Requirements for each post:\n"
        "- Under 280 characters (excluding the image link line)\n"
        "- Technical hook in first line\n"
        "- One clear insight or takeaway\n"
        "- No emojis, no markdown, plain text only\n"
        "- Engineer-style tone: direct, pragmatic\n\n"
        "Output format (STRICT):\n"
        "POST 1:\n"
        "IMAGE: <image search query for Unsplash, e.g. 'cybersecurity code terminal'>\n"
        "TEXT: <post text under 280 chars>\n\n"
        "POST 2:\n"
        "IMAGE: <image search query>\n"
        "TEXT: <post text>\n"
        "..."
    ),
    expected_output="3-5 X posts, each with an image search query and text under 280 characters.",
    agent=writer,
    context=[plan_task],
)

crew = Crew(
    agents=[planner, writer],
    tasks=[plan_task, write_task],
    process=Process.sequential,
    verbose=True,
)
