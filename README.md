# Music Lyrics Thematic Analysis Across Eras

<p align="center">
  <img src="https://img.shields.io/badge/NLP-Lyrics%20Analysis-blueviolet?style=for-the-badge" />
  <img src="https://img.shields.io/badge/LLM-Ollama%20%7C%20Qwen3-0A84FF?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Data-Genius%20API-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Python-End--to--End-2ea44f?style=for-the-badge" />
</p>

<p align="center">
  A portfolio-ready research repository for large-scale thematic analysis of song lyrics across eras, combining API retrieval, lyric scraping, local LLM classification, structured caching, aggregation, and visualization.
</p>

---

## Overview

This project builds an end-to-end computational pipeline for analyzing how lyrical themes shift across decades of popular music. It collects songs from curated artist lists, retrieves lyrics through Genius, classifies each song across 12 thematic categories with an Ollama-hosted LLM, aggregates the results by era, and produces publication-style trend charts.

The code is stronger than a simple notebook or plotting script because it integrates multiple engineering layers into one workflow:
- API interaction and metadata retrieval
- Web scraping and text cleaning
- Deterministic caching for lyrics and model outputs
- Structured prompt engineering for multi-label classification
- JSON validation and failure handling
- Song-level and era-level tabular outputs
- Multi-panel visualization of domain trends

## Technical competence highlighted by this repo

### End-to-end pipeline design
The script moves from raw cultural artifacts to reproducible outputs in a full pipeline: artist selection, song retrieval, lyric extraction, LLM scoring, result aggregation, CSV export, and final chart generation.

### Applied LLM engineering
The analysis uses a strict 12-category framework with explicit definitions, indicators, and a fixed JSON response schema. That design reduces ambiguity and makes the LLM output machine-readable for downstream analysis.

### Robust data workflow
The project implements two layers of caching: one for lyrics and one for LLM analyses. This improves speed, lowers repeated API calls, and makes long-running multi-artist analysis more practical.

### Research-oriented analytics
Each song is treated as a multi-label observation rather than being forced into a single class. The code then converts those song-level labels into era-level percentages and intensity summaries that support cultural trend interpretation.

## Thematic framework

The analysis uses 12 categories grouped into four conceptual domains:

- **Meaning & Purpose:** Faith_Transcendence, Nihilism_Despair, Materialism, Hedonism
- **Self & Identity:** Self_Empowerment, Authenticity_Vulnerability, Isolation_Alienation
- **Relationships:** Love_Connection, Conflict_Aggression
- **Social Orientation:** Social_Justice_Protest, Rebellion_Rage, Celebration_Hope

Each category includes a definition, interpretive lens, and indicator list embedded directly in code so that the classification criteria remain explicit and reproducible.

## Repository structure

```text
music-lyrics-thematic-analysis/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   └── bug_report.md
│   └── pull_request_template.md
├── assets/
│   └── domains_trends.jpg
├── docs/
│   ├── methodology.md
│   ├── plot-interpretation.md
│   ├── repo-tour.md
│   └── technical-summary.md
├── reports/
│   └── paste-2.txt
├── src/
│   └── music_thematic_analysis.py
├── .gitignore
├── CITATION.cff
├── LICENSE
├── README.md
└── requirements.txt
```

## Final visualization

The final domain plot summarizes cross-era thematic prevalence for all 12 categories grouped into four panels.

<p align="center">
  <img src="assets/domains_trends.jpg" alt="Domain-level theme trends across musical eras" width="900"/>
</p>

## How the code works

1. A curated artist database organizes artists by era and genre.
2. A custom Genius client searches artists and retrieves top songs.
3. Lyrics are scraped from Genius song pages with HTML parsing and fallback selectors.
4. Lyrics are cached locally so repeated runs reuse prior results.
5. An Ollama-based analyzer prompts a local model to score all 12 categories.
6. The returned JSON is validated and stored in a second cache.
7. Song-level outputs are converted into era-level summary tables.
8. Visualization functions generate trend plots by category or by domain.

## Why this project stands out

This repository demonstrates practical skills in:
- Python systems design
- API usage and scraping
- LLM prompt engineering
- data validation and caching
- computational humanities style analysis
- visualization and research communication

It is well suited as a portfolio project for roles involving NLP, applied AI, data science, digital humanities, or research engineering.

## Files included

- `src/music_thematic_analysis.py`: main analysis code
- `assets/domains_trends.jpg`: final visualization
- `reports/paste-2.txt`: original pasted source text
- `docs/`: polished documentation for methods and interpretation

## Usage notes

Before running the full pipeline, you should provide your own Genius API token and have Ollama available locally with the configured model. The original script references a token directly in configuration; for a public repo, move credentials to environment variables before publishing.

## Suggested next upgrades

- Add a `.env.example` for secrets management
- Save intermediate CSV outputs in a versioned `results/` directory
- Add automated tests for JSON validation and cache behavior
- Add a reproducible environment file or Docker setup
