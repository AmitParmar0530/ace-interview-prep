# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

This is an Amazon SDE II interview preparation workspace. It contains study materials, notes, and resources for acing Amazon technical interviews.

## Current Contents

- `documents/System Design Amazon Interview.docx` — System design interview notes and frameworks (Word format; convert to `.md` or `.txt` to make content accessible in future sessions)

## Working With This Repo

There is no code to build or test. Future sessions should focus on:
- Helping create or expand study materials (LeetCode patterns, system design, behavioral questions)
- Reviewing and critiquing interview answers
- Adding new documents/notes in Markdown format for easier reading

## Global Skills

See `skills.md` for rules that apply to all tasks in this repo.

## Document-to-Website Workflow

Source prompt: `documents/website-generation-prompt.md`

To generate a website from a document:
1. Provide the prompt from `website-generation-prompt.md` + the source document content
2. Output goes into `documents/<topic-name>/` (index.html, styles.css, script.js)
3. Update the changelog in `website-generation-prompt.md` after any prompt changes

## Suggested Structure (if expanded)

```
ace-interview-prep/
├── system-design/          # System design topics and diagrams
├── coding/                 # LeetCode patterns, data structures, algorithms
├── behavioral/             # Leadership principles + STAR stories
└── documents/
    ├── website-generation-prompt.md   # Master prompt for doc → website conversion
    ├── System Design Amazon Interview.docx
    └── <topic-name>/       # Generated websites per document
        ├── index.html
        ├── styles.css
        └── script.js
```
