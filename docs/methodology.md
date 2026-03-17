# Methodology

## Objective
Analyze thematic trends in popular music lyrics across multiple eras using a 12-category framework and local LLM-based classification.

## Pipeline steps
1. Define eras, genres, and representative artists.
2. Use Genius metadata search to find artists and songs.
3. Scrape lyrics from Genius pages.
4. Cache raw lyrics locally.
5. Prompt an Ollama-served LLM with category definitions and scoring instructions.
6. Validate the returned JSON structure.
7. Store song-level results in tabular form.
8. Aggregate category presence and intensity by era.
9. Generate cross-era plots.

## Classification design
Each category is evaluated for:
- binary presence, 0 or 1
- intensity, from 0 to 10

This supports multi-label thematic interpretation rather than forcing one dominant class per song.

## Output products
- Song-level analysis tables
- Era summary tables
- Domain trend plots
- Optional all-category trend plots
