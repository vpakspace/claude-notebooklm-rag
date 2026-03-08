#!/usr/bin/env bash
#
# Quick research workflow via NotebookLM CLI.
#
# Usage:
#   ./scripts/research.sh "Topic Name" url1 url2 url3 ...
#
# Example:
#   ./scripts/research.sh "AI Agents" \
#     "https://arxiv.org/abs/2308.11432" \
#     "https://lilianweng.github.io/posts/2023-06-23-agent/"
#
# Prerequisites:
#   pip install "notebooklm-py[browser]"
#   notebooklm login

set -euo pipefail

if [ $# -lt 2 ]; then
    echo "Usage: $0 \"Topic Name\" url1 [url2 url3 ...]"
    exit 1
fi

TOPIC="$1"
shift
URLS=("$@")

echo "=== Research: $TOPIC ==="
echo ""

# 1. Create notebook
echo "Creating notebook..."
NB_JSON=$(notebooklm create "$TOPIC" --json)
NB_ID=$(echo "$NB_JSON" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "  Notebook: $NB_ID"

# 2. Set context
notebooklm use "$NB_ID"

# 3. Add sources
echo ""
echo "Adding ${#URLS[@]} sources..."
for url in "${URLS[@]}"; do
    echo "  + $url"
    notebooklm source add "$url" 2>&1 | sed 's/^/    /'
done

# 4. Wait for processing
echo ""
echo "Waiting for sources to be indexed..."
sleep 10

# 5. Ask summary question
echo ""
echo "Asking for summary..."
echo "---"
notebooklm ask "Provide a comprehensive summary of all sources. What are the key findings, common themes, and notable disagreements?"
echo "---"

# 6. Generate mind map (instant)
echo ""
echo "Generating mind map..."
notebooklm generate mind-map
notebooklm download mind-map "./output/${TOPIC// /_}_mindmap.json" 2>/dev/null || true

echo ""
echo "Done! Notebook '$TOPIC' is ready."
echo "  Ask more:     notebooklm ask \"your question\""
echo "  Podcast:      notebooklm generate audio --wait"
echo "  Quiz:         notebooklm generate quiz"
echo "  Flashcards:   notebooklm generate flashcards"
