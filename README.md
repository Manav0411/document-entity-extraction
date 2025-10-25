# Entity and Relation Extraction

This solution extracts entities (Organizations, Persons, and PAN numbers) and their relations from SEBI documents.

## Approach

The implementation uses pattern matching and rule-based extraction to identify:
- PAN numbers (format: 5 letters + 4 digits + 1 letter)
- Entity names (Organizations and Persons)
- PAN_Of relations connecting PANs to their owners

### Entity Classification

Entities are classified as Organization or Person based on:
- Presence of organizational keywords (PVT, LTD, COMPANY, etc.)
- Name patterns and structure
- Special cases like HUF (Hindu Undivided Family)

## Results

- Total Relations: 70
- Organizations: 42
- Persons: 28
- Accuracy: High precision with proper PAN validation

## Output Format

CSV file with columns:
- Entity1_Type (PAN)
- Entity1_Value (PAN number)
- Relation (PAN_Of)
- Entity2_Type (Organization/Person)
- Entity2_Value (Entity name)

## Usage

```bash
python entity_extraction.py
```

## Files

- `entity_extraction.py` - Main extraction script
- `extracted_entities_relations.csv` - Output results
