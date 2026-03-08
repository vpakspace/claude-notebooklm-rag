"""
Batch processing: create multiple notebooks and query them.

Usage:
    python examples/batch_notebooks.py

Prerequisites:
    pip install "notebooklm-py[browser]"
    notebooklm login
"""

import asyncio
import sys

from notebooklm import NotebookLMClient


RESEARCH_TOPICS = [
    {
        "title": "Research: RAG Systems",
        "sources": [
            "https://arxiv.org/abs/2005.11401",
        ],
        "question": "What are the key components of a RAG system?",
    },
    {
        "title": "Research: Knowledge Graphs",
        "sources": [
            "https://arxiv.org/abs/2003.02320",
        ],
        "question": "How do knowledge graphs improve information retrieval?",
    },
    {
        "title": "Research: LLM Agents",
        "sources": [
            "https://arxiv.org/abs/2308.11432",
        ],
        "question": "What are the main patterns for building LLM agents?",
    },
]


async def batch_process() -> None:
    """Create notebooks and run queries in batch."""

    async with await NotebookLMClient.from_storage() as client:
        notebooks = []

        # Create notebooks and add sources
        for topic in RESEARCH_TOPICS:
            print(f"\n--- {topic['title']} ---")

            nb = await client.notebooks.create(topic["title"])
            print(f"  Created: {nb.id}")

            for url in topic["sources"]:
                print(f"  Adding source: {url}")
                await client.sources.add_url(nb.id, url, wait=True)

            notebooks.append((nb, topic))

        # Query all notebooks
        print("\n\n=== Results ===\n")
        for nb, topic in notebooks:
            result = await client.chat.ask(nb.id, topic["question"])
            print(f"--- {topic['title']} ---")
            print(f"Q: {topic['question']}")
            print(f"A: {result.answer[:300]}...")
            print()


if __name__ == "__main__":
    try:
        asyncio.run(batch_process())
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(1)
