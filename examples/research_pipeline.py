"""
End-to-end research pipeline using notebooklm-py.

Creates a notebook, adds sources, asks questions, and generates a podcast.

Usage:
    python examples/research_pipeline.py

Prerequisites:
    pip install "notebooklm-py[browser]"
    notebooklm login
"""

import asyncio
import sys

from notebooklm import NotebookLMClient


async def research_pipeline(
    topic: str,
    urls: list[str],
    questions: list[str],
) -> None:
    """Run a complete research pipeline."""

    async with await NotebookLMClient.from_storage() as client:
        # 1. Create notebook
        print(f"Creating notebook: '{topic}'...")
        nb = await client.notebooks.create(topic)
        print(f"  Notebook ID: {nb.id}")

        # 2. Add sources
        print(f"\nAdding {len(urls)} sources...")
        for url in urls:
            print(f"  Adding: {url}")
            source = await client.sources.add_url(nb.id, url, wait=True)
            print(f"    Source ID: {source.source_id} — {source.title}")

        # 3. Ask questions
        print("\nAsking questions...")
        for q in questions:
            print(f"\n  Q: {q}")
            result = await client.chat.ask(nb.id, q)
            print(f"  A: {result.answer[:500]}...")

        # 4. Generate podcast
        print("\nStarting podcast generation (this takes 10-20 minutes)...")
        status = await client.artifacts.generate_audio(
            nb.id,
            instructions=f"Focus on key findings about {topic}. "
            "Use a conversational, engaging style.",
        )
        print(f"  Task ID: {status.task_id}")
        print("  Waiting for completion...")

        await client.artifacts.wait_for_completion(nb.id, status.task_id)

        # 5. Download
        output_path = f"./{topic.lower().replace(' ', '_')}_podcast.mp3"
        await client.artifacts.download_audio(nb.id, output_path)
        print(f"\nPodcast saved to: {output_path}")


if __name__ == "__main__":
    topic = "Microservices vs Monolith Architecture"
    urls = [
        "https://martinfowler.com/articles/microservices.html",
        "https://www.joelonsoftware.com/2001/10/14/in-defense-of-not-invented-here-syndrome/",
    ]
    questions = [
        "What are the main arguments for microservices?",
        "What are the risks and downsides?",
        "When should you NOT use microservices?",
    ]

    try:
        asyncio.run(research_pipeline(topic, urls, questions))
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(1)
