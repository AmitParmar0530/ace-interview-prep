#!/usr/bin/env python3
"""Generate a static website from a .docx document using Claude with prompt caching."""

import argparse
import re
import sys
from pathlib import Path

import anthropic
from docx import Document


def slugify(name: str) -> str:
    stem = Path(name).stem
    stem = stem.lower()
    stem = re.sub(r"[^a-z0-9]+", "-", stem)
    return stem.strip("-")


def extract_docx_text(path: Path) -> str:
    doc = Document(str(path))
    return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())


def parse_code_blocks(text: str) -> dict:
    """Extract index.html, styles.css, script.js from fenced code blocks."""
    patterns = [
        (r"```(?:html)[^\n]*\n(.*?)```", "index.html"),
        (r"```(?:css)[^\n]*\n(.*?)```", "styles.css"),
        (r"```(?:javascript|js)[^\n]*\n(.*?)```", "script.js"),
    ]
    files = {}
    for pattern, filename in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            files[filename] = match.group(1)
    return files


def main():
    parser = argparse.ArgumentParser(description="Generate a website from a .docx document")
    parser.add_argument("document", help="Path to the .docx (or .txt/.md) source file")
    args = parser.parse_args()

    doc_path = Path(args.document)
    if not doc_path.exists():
        print(f"Error: '{doc_path}' not found.", file=sys.stderr)
        sys.exit(1)

    # Load the master prompt — this is the stable system prompt that gets cached
    prompt_path = Path(__file__).parent / "documents" / "website-generation-prompt.md"
    if not prompt_path.exists():
        print(f"Error: master prompt not found at {prompt_path}", file=sys.stderr)
        sys.exit(1)
    system_prompt = prompt_path.read_text(encoding="utf-8")

    # Extract document text
    if doc_path.suffix.lower() == ".docx":
        doc_text = extract_docx_text(doc_path)
    else:
        doc_text = doc_path.read_text(encoding="utf-8")

    if not doc_text.strip():
        print("Error: document appears to be empty.", file=sys.stderr)
        sys.exit(1)

    # Determine output directory from filename
    topic_name = slugify(doc_path.name)
    output_dir = Path(__file__).parent / "documents" / topic_name
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Document : {doc_path.name}")
    print(f"Output   : {output_dir}")
    print(f"Topic    : {topic_name}")
    print("\nGenerating website...\n")

    client = anthropic.Anthropic()

    full_response = ""

    # Stream the response — website generation can be very long
    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=64000,
        system=[
            {
                "type": "text",
                "text": system_prompt,
                # Cache the stable master prompt — reused across all document conversions
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": (
                    f"Convert the following document into a website.\n\n"
                    f"Output files to: documents/{topic_name}/\n\n"
                    f"--- DOCUMENT START ---\n\n{doc_text}\n\n--- DOCUMENT END ---"
                ),
            }
        ],
    ) as stream:
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)
            full_response += chunk

        final_message = stream.get_final_message()

    print("\n")

    # Write output files
    files = parse_code_blocks(full_response)

    if not files:
        print("Warning: no fenced code blocks found — saving full response as index.html")
        files["index.html"] = full_response

    for filename, content in files.items():
        out_path = output_dir / filename
        out_path.write_text(content, encoding="utf-8")
        print(f"Written: {out_path}")

    # Cache statistics
    usage = final_message.usage
    cache_created = getattr(usage, "cache_creation_input_tokens", 0) or 0
    cache_read = getattr(usage, "cache_read_input_tokens", 0) or 0

    print("\n--- Token Usage ---")
    print(f"  Input (uncached):        {usage.input_tokens:>8,}")
    print(f"  Cache write (1.25×):     {cache_created:>8,}")
    print(f"  Cache read  (0.10×):     {cache_read:>8,}")
    print(f"  Output:                  {usage.output_tokens:>8,}")

    if cache_read:
        print("\n✓ Cache HIT — master prompt was served from cache (saved ~90% on those tokens)")
    elif cache_created:
        print("\n→ Cache WRITE — master prompt cached. Next run will get a cache hit.")
    else:
        print("\n✗ No cache activity detected (prompt may be too short to cache, min ~1024 tokens)")


if __name__ == "__main__":
    main()
