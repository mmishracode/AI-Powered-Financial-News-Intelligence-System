# Stock Impact Analysis Agent Directive

## Goal
Map extracted entities to specific stock tickers and assign confidence scores (Direct Mention=100%, Sector=60-80%, Regulatory=Variable) to facilitate actionable financial intelligence.

## Input
- A list of stories with extracted entities (`.tmp/stories_with_entities.json`).

## Tool to Use
- `execution/map_stock_impact.py`

## Output
- A JSON file containing stories with an added `impacts` field: `.tmp/stories_with_impact.json`.

## Error Handling & Edge Cases
- **Unmapped Entities**: If a company is extracted but not in the ticker map, it should be ignored or marked as "Private/Unknown" rather than crashing.
- **False Positives**: If an entity is mapped incorrectly (e.g., "GAP" clothing vs "gap" common noun), relying on the Extraction step's entity type filter (ORG) is crucial.
- **Self-Annealing Loop**: If the mapping coverage is low, update the `ENTITY_MAP` in `map_stock_impact.py` or switch to a dynamic lookup API. Update the directive to reflect new data sources.
