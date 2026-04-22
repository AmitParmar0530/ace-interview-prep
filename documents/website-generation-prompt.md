# Website Generation Prompt

> **Purpose:** Master prompt for converting technical documents into modern static websites.
> **Usage:** Provide this prompt + a source document to generate a complete static website.
> **Last updated:** 2026-04-21

---

## Prompt

You are a senior frontend engineer and technical documentation expert.

### TASK
Convert the provided work document into a modern, clean, and fully responsive static website.

### GOAL
The website should help engineers quickly understand concepts with clear structure, visuals, and easy navigation.

### INPUT
A document containing technical content (system design, APIs, explanations, etc.)

---

## OUTPUT REQUIREMENTS

### 1. WEBSITE STRUCTURE
- Create a multi-section single-page website OR multi-page (if content is large)
- Sections:
  - Hero (Title + short description)
  - Table of Contents (sticky sidebar or top navigation)
  - Each topic as a separate section
  - Summary / Key Takeaways
  - Footer

### 2. UI/UX DESIGN
- Clean, modern UI (inspired by Stripe / Notion / ByteByteGo)
- Use cards, sections, spacing for readability
- Responsive for desktop + mobile
- Sticky navigation for quick jumps

### 3. CONTENT RENDERING
Convert explanations into:
- Headings
- Bullet points
- Highlighted notes / warnings
- Code blocks with syntax highlighting

Add diagrams using:
- Simple HTML/CSS diagrams OR
- Mermaid.js flowcharts

### 4. ENGINEERING FRIENDLY
Include:
- Flow diagrams
- Tables for comparison
- Visual blocks for key concepts
- Emphasize clarity over verbosity

### 5. TECH STACK
- Pure HTML + CSS + minimal JavaScript (no heavy frameworks)
- Optional: Tailwind CSS for styling
- Use Prism.js or Highlight.js for code syntax

### 6. OUTPUT FORMAT
Provide:
- `index.html`
- `styles.css`
- `script.js` (if needed)

Code should be clean, modular, and production-ready.

### 7. EXTRA FEATURES
- Smooth scrolling
- Copy-to-clipboard for code blocks
- Collapsible sections (for long content)
- Dark mode toggle (optional)

### 8. QUALITY
- Semantic HTML
- Accessible (ARIA where needed)
- SEO-friendly structure

---

## IMPORTANT RULES
- Do NOT skip any content from the document
- Simplify language where needed, but preserve meaning
- Convert complex parts into visual representations where possible

---

## Output File Structure

```
documents/
└── <topic-name>/
    ├── index.html
    ├── styles.css
    └── script.js
```

---

## Changelog

| Date       | Change                          |
|------------|---------------------------------|
| 2026-04-21 | Initial prompt created          |
