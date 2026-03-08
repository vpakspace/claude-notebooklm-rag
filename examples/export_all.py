"""
Export all artifact types from an existing notebook.

Usage:
    python examples/export_all.py <notebook_id>

Prerequisites:
    pip install "notebooklm-py[browser]"
    notebooklm login
"""

import asyncio
import os
import sys

from notebooklm import NotebookLMClient


async def export_all(notebook_id: str, output_dir: str = "./output") -> None:
    """Generate and export all artifact types from a notebook."""

    os.makedirs(output_dir, exist_ok=True)

    async with await NotebookLMClient.from_storage() as client:
        # Mind map (synchronous — instant result)
        print("Generating mind map...")
        try:
            await client.artifacts.generate_mind_map(notebook_id)
            await client.artifacts.download_mind_map(
                notebook_id, f"{output_dir}/mindmap.json"
            )
            print("  Saved: mindmap.json")
        except Exception as e:
            print(f"  Failed: {e}")

        # Report (study guide)
        print("Generating study guide...")
        try:
            status = await client.artifacts.generate_report(
                notebook_id, format="study-guide"
            )
            await client.artifacts.wait_for_completion(
                notebook_id, status.task_id
            )
            await client.artifacts.download_report(
                notebook_id, f"{output_dir}/study_guide.md"
            )
            print("  Saved: study_guide.md")
        except Exception as e:
            print(f"  Failed: {e}")

        # Quiz
        print("Generating quiz...")
        try:
            status = await client.artifacts.generate_quiz(
                notebook_id, difficulty="medium"
            )
            await client.artifacts.wait_for_completion(
                notebook_id, status.task_id
            )
            await client.artifacts.download_quiz(
                notebook_id, f"{output_dir}/quiz.json", format="json"
            )
            print("  Saved: quiz.json")
        except Exception as e:
            print(f"  Failed: {e}")

        # Flashcards
        print("Generating flashcards...")
        try:
            status = await client.artifacts.generate_flashcards(
                notebook_id, difficulty="medium"
            )
            await client.artifacts.wait_for_completion(
                notebook_id, status.task_id
            )
            await client.artifacts.download_flashcards(
                notebook_id, f"{output_dir}/flashcards.md", format="markdown"
            )
            print("  Saved: flashcards.md")
        except Exception as e:
            print(f"  Failed: {e}")

        # Audio (podcast) — long operation
        print("Generating podcast (10-20 min)...")
        try:
            status = await client.artifacts.generate_audio(
                notebook_id,
                instructions="Create an engaging overview of the material",
            )
            await client.artifacts.wait_for_completion(
                notebook_id, status.task_id
            )
            await client.artifacts.download_audio(
                notebook_id, f"{output_dir}/podcast.mp3"
            )
            print("  Saved: podcast.mp3")
        except Exception as e:
            print(f"  Failed: {e}")

    print(f"\nAll exports saved to: {output_dir}/")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python examples/export_all.py <notebook_id>")
        print("\nGet notebook IDs with: notebooklm list")
        sys.exit(1)

    notebook_id = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./output"

    try:
        asyncio.run(export_all(notebook_id, output_dir))
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(1)
