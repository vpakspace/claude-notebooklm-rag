# Claude Code + NotebookLM RAG

Free RAG system that connects [Claude Code](https://docs.anthropic.com/en/docs/claude-code) with [Google NotebookLM](https://notebooklm.google.com/) via [notebooklm-py](https://github.com/teng-lin/notebooklm-py).

**The idea is simple:** let Claude Code orchestrate NotebookLM programmatically. All heavy analytics runs on Google's Gemini (for free), while Claude acts as the orchestrator — creating notebooks, loading sources, asking questions, and generating content.

## Why This Matters

| Approach | Pros | Cons |
|----------|------|------|
| Feed everything to Claude | Simple | Context window limits, expensive tokens, hallucinations |
| Use NotebookLM manually | Free, grounded answers | No API, copy-paste workflow |
| Build your own RAG | Full control | Time, money, maintenance |
| **Claude Code + NotebookLM** | **Free, grounded, automated** | **Unofficial API** |

### What You Get

- **Token savings** — Gemini processes bulk data, not Claude. You only spend tokens on orchestration
- **No hallucinations** — NotebookLM answers strictly from your uploaded sources with citations
- **Extended export** — Markdown, JSON, MP3, MP4 and more (beyond web UI capabilities)
- **Batch processing** — Programmatically create notebooks, add hundreds of sources, generate content
- **Content generation** — Podcasts, videos, slides, infographics, quizzes, flashcards, mind maps, reports

## Quick Start

### 1. Install notebooklm-py

```bash
pip install "notebooklm-py[browser]"
playwright install chromium
```

### 2. Authenticate

```bash
notebooklm login
```

Opens a Chromium browser — sign in with your Google account. Session is saved locally at `~/.notebooklm/` and lasts several weeks.

Verify it works:

```bash
notebooklm list
```

### 3. Install Claude Code Skill

```bash
notebooklm skill install
```

This adds a custom skill to Claude Code that teaches it how to work with NotebookLM. After installation, Claude understands commands like `/notebooklm generate audio` and responds to natural language like "create a podcast from this notebook".

## Usage

### Via CLI

```bash
# 1. Create a notebook
notebooklm create "Research: microservices vs monolith"

# 2. Set context (so you don't pass ID every time)
notebooklm use <notebook_id>

# 3. Add sources — URLs, PDFs, YouTube, plain text
notebooklm source add "https://martinfowler.com/articles/microservices.html"
notebooklm source add "./architecture-report.pdf"
notebooklm source add "https://youtube.com/watch?v=..."
notebooklm source add --text "My notes" --title "Notes"

# 4. Ask questions — answers strictly from sources
notebooklm ask "What are the main arguments for and against microservices?"
notebooklm ask "Are there contradictions between sources?"

# 5. Generate content
notebooklm generate audio --wait          # podcast (10-20 min generation)
notebooklm generate quiz --difficulty hard # quiz
notebooklm generate flashcards            # flashcards
notebooklm generate mind-map              # mind map (sync, instant)
notebooklm generate infographic --orientation portrait
notebooklm generate report --type study-guide
notebooklm generate slide-deck
notebooklm generate video --style whiteboard --wait

# 6. Download results
notebooklm download audio ./podcast.mp3
notebooklm download quiz ./quiz.json --format json
notebooklm download flashcards ./cards.md --format markdown
notebooklm download mind-map ./mindmap.md
```

### Via Python API

```python
import asyncio
from notebooklm import NotebookLMClient

async def research_pipeline():
    async with await NotebookLMClient.from_storage() as client:
        # Create notebook
        nb = await client.notebooks.create("My Research")

        # Add sources
        urls = [
            "https://example.com/article-1",
            "https://example.com/article-2",
        ]
        for url in urls:
            await client.sources.add_url(nb.id, url, wait=True)

        # Ask questions
        result = await client.chat.ask(nb.id, "Summarize key findings")
        print(result.answer)

        # Generate podcast
        status = await client.artifacts.generate_audio(
            nb.id, instructions="conversational style"
        )
        await client.artifacts.wait_for_completion(nb.id, status.task_id)
        await client.artifacts.download_audio(nb.id, "podcast.mp3")

asyncio.run(research_pipeline())
```

### Via Claude Code (Natural Language)

After installing the skill, just ask Claude:

```
> Create a notebook "Blockchain", add these 5 links
  and generate an infographic with key framework differences.

> Download the quiz from "Architecture" notebook as JSON.

> /notebooklm generate video --style kawaii
```

## Advanced Scenarios

### Web Research via NotebookLM

NotebookLM can search the web and add results as sources:

```bash
# Start deep research (async)
notebooklm source add-research "quantum computing" \
    --mode deep --no-wait

# Wait for completion and import found sources
notebooklm research wait --import-all --timeout 300
```

### Batch Processing Multiple Notebooks

```bash
# Target specific notebooks without changing context
notebooklm ask -n <notebook_id_1> "Key takeaways?"
notebooklm ask -n <notebook_id_2> "Summary?"
```

### Partial IDs

No need to copy full UUIDs. A unique prefix is enough:

```bash
notebooklm use abc    # matches abc123-def456-...
```

## Examples

See the [`examples/`](examples/) directory:

| File | Description |
|------|-------------|
| [`research_pipeline.py`](examples/research_pipeline.py) | End-to-end research workflow with sources, Q&A, and podcast |
| [`batch_notebooks.py`](examples/batch_notebooks.py) | Create and process multiple notebooks in batch |
| [`export_all.py`](examples/export_all.py) | Export all artifact types from a notebook |

See the [`scripts/`](scripts/) directory:

| File | Description |
|------|-------------|
| [`research.sh`](scripts/research.sh) | Shell script for quick research workflow |

## Practical Tips

### Authentication
- Session lasts several weeks. If commands fail with auth errors, just run `notebooklm login` again
- For CI/CD, pass auth via `NOTEBOOKLM_AUTH_JSON` environment variable

### Content Generation
- Audio and video generation is async, takes 10-30 minutes. Don't use `--wait` in time-critical scripts
- Mind map is the only synchronous generation — result comes instantly

### Limits
- Free Google account: ~50 requests/day to NotebookLM
- Up to 50 sources per notebook
- If you hit limits, use another Google account

### Security
- This is an unofficial library using internal Google APIs. They may change without warning
- Credentials are stored locally at `~/.notebooklm/`. Don't commit this directory to git
- For personal projects and prototypes this is fine. For production — use at your own risk

## Project Structure

```
claude-notebooklm-rag/
├── README.md
├── requirements.txt
├── examples/
│   ├── research_pipeline.py    # End-to-end research workflow
│   ├── batch_notebooks.py      # Batch notebook processing
│   └── export_all.py           # Export all artifact types
└── scripts/
    └── research.sh             # Quick research via CLI
```

## Limitations

1. **Unofficial API** — Google can change internal endpoints anytime. The library is actively maintained (latest: v0.3.3), but no stability guarantees
2. **Free tier limits** — ~50 requests/day, limited generations. NotebookLM Plus removes some limits
3. **Generation time** — Audio and video take 10-30 minutes. Not instant
4. **Personal projects only** — Using internal APIs may violate Google's terms. Use at your own risk

## Links

- [notebooklm-py on GitHub](https://github.com/teng-lin/notebooklm-py) — the core library
- [CLI Reference](https://github.com/teng-lin/notebooklm-py/blob/main/docs/cli.md) — full command reference
- [Original article (Habr, Russian)](https://habr.com/ru/articles/1007062/) — the article that inspired this project
- [Claude Code Docs](https://docs.anthropic.com/en/docs/claude-code) — Claude Code documentation

## License

MIT
