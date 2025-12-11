# Entity Extraction Agent Directive

## Goal
Extract structured market entities (Companies, Sectors, Regulators, People, Events) from unique news stories with $\ge90\%$ precision to enable downstream impact analysis.

## Input
- A list of unique stories from the Deduplication Agent (`.tmp/unique_stories.json`).

## Tool to Use
- `execution/extract_entities.py`

## Output
- A JSON file containing stories with an added `entities` field: `.tmp/stories_with_entities.json`.

## Error Handling & Edge Cases
- **Ambiguous Entities**: If an entity is ambiguous (e.g., "Apple" fruit vs company), relies on the NER model's context sensitivity.
- **Model Failure**: If the NER model fails to load (e.g., missing `en_core_web_sm`), the script should attempt to download it or fail gracefully with a clear error message.
- **Self-Annealing Loop**: If extraction accuracy drops or specific important entities are consistently missed, consider fine-tuning the model or adding a regex-based pre-processing step to `extract_entities.py`, then update this directive.
