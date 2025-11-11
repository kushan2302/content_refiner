# Walmart Content Refiner

AI-powered pipeline that generates Walmart-compliant product listings with automated validation.

## Quick Start

### 1. Install Dependencies

```bash
# Install uv if needed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync dependencies from pyproject.toml
uv sync
```

### 2. Configure Environment

Create `.env` file:

```bash
AZURE_OPENAI_API_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_API_VERSION=2023-05-15
AZURE_MODEL_NAME=gpt-4o

INPUT_FILE_PATH=walmart_content_refiner_input.csv
OUTPUT_FILE_PATH=result.csv
```

### 3. Run

```bash
uv run main.py
```

## What It Does

Reads product data from CSV and generates:
- Walmart-safe title with brand name
- 8 HTML bullet points (≤85 chars each)
- SEO description (120-160 words)
- Meta title (≤70 chars) and meta description (≤160 chars)
- Violation report for any compliance issues

## Input CSV Columns

- `brand` - Product brand
- `product_type` - Type of product
- `attributes` - Keywords (comma-separated)
- `current_description` - Reference text
- `current_bullets` - Reference bullets

## Compliance Rules

- **Banned words**: cosplay, weapon, knife, UV, premium, perfect, medical terms
- **Exactly 8 bullets**, each ≤85 characters
- **Description**: 120-160 words
- **Brand name** must appear in title
- **Keywords** from attributes must be included

## Project Structure

```
├── main.py                      # Run this
├── product_content_pipeline.py  # Main logic
├── platform_config.py           # Walmart rules
├── prompt_builder.py            # LLM prompts
├── content_validator.py         # Validation checks
├── llm.py                       # Azure OpenAI connection
├── pyproject.toml               # Dependencies (managed by uv)
├── uv.lock                      # Lock file
└── .env                         # Your API keys (don't commit!)
```

## Dependencies

All dependencies are defined in `pyproject.toml`:
- pandas
- openai
- python-dotenv

To add new dependencies:
```bash
uv add package-name
```

## Troubleshooting

**"Missing environment variables"** - Check your `.env` file has all required keys

**"No JSON found"** - LLM response failed, check `pipeline.log` for details

**"Description too short/long"** - Adjust word limits in `main.py` config

## Customization

Change Walmart rules in `main.py`:

```python
walmart_config = PlatformConfig(
    platform_name="Walmart",
    banned_words=['your', 'words'],
    bullet_count=8,
    bullet_max_length=85,
    description_min_words=120,
    description_max_words=160,
    meta_title_max_length=70,
    meta_description_max_length=160
)
```

## Output

Results saved to `result.csv` with all generated fields + `violations` column.

## Notes

- Takes ~3-5 seconds per product
- Logs saved to `pipeline.log`
- Never commit `.env` file
- Dependencies locked in `uv.lock`

---
