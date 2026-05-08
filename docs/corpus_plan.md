# Corpus Construction Plan

## 1. Goal

Build the initial corpus for the E-commerce Customer Support Agent MVP.

The corpus should support four near-term tasks:

- FAQ / policy retrieval
- intent routing
- slot extraction
- tool selection and parameter extraction evaluation

The runtime system must not depend directly on raw third-party dataset layouts. Raw data should be downloaded into `data/raw/`, then normalized into internal JSONL files under `data/processed/`.

## 2. Target Internal Outputs

```text
data/processed/
├── knowledge_base/
│   └── knowledge_base.v1.jsonl
├── conversation_cases/
│   └── conversation_cases.v1.jsonl
├── tool_eval/
│   └── tool_eval.v1.jsonl
└── db_seed/
    ├── shipments.v1.csv
    ├── refunds.v1.csv
    └── tickets.v1.csv
```

## 3. Recommended Public Datasets

### 3.1 FAQ / Policy Cold Start

#### `dltdojo/ecommerce-faq-chatbot-dataset`

- Source: Hugging Face
- Format: Parquet
- Size: small, suitable for cold-start FAQ examples
- Use for: `knowledge_base`
- Priority: high
- Download method: script download

```bash
export HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/download_raw_datasets.py --dataset dltdojo/ecommerce-faq-chatbot-dataset --output data/raw/faq/dltdojo_ecommerce_faq
```

### 3.2 Customer Support QA / Dialogue Cases

#### `rjac/e-commerce-customer-support-qa`

- Source: Hugging Face
- Format: Parquet
- License: MIT
- Size: about 1,000 rows
- Use for: `conversation_cases`, `knowledge_base`, router examples
- Priority: high
- Download method: script download

```bash
export HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/download_raw_datasets.py --dataset rjac/e-commerce-customer-support-qa --output data/raw/support_qa/rjac_ecommerce_customer_support_qa
```

#### `bitext/Bitext-retail-ecommerce-llm-chatbot-training-dataset`

- Source: Hugging Face
- Format: CSV
- License: CDLA-Sharing-1.0
- Size: 10K to 100K rows
- Use for: intent routing, customer wording diversity, FAQ-like answer patterns
- Priority: high
- Download method: script download

```bash
export HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/download_raw_datasets.py --dataset bitext/Bitext-retail-ecommerce-llm-chatbot-training-dataset --output data/raw/support_qa/bitext_retail_ecommerce
```

### 3.3 Tool Calling / Routing Evaluation

#### `rescommons/Full-Ecom-Chatbot-Dataset`

- Source: Hugging Face
- Format: dataset viewer / structured records
- Use for: `tool_eval`, tool-call examples, route and parameter extraction tests
- Priority: medium
- Download method: script download if license and access are acceptable

```bash
export HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/download_raw_datasets.py --dataset rescommons/Full-Ecom-Chatbot-Dataset --output data/raw/tool_eval/rescommons_full_ecom_chatbot
```

#### `Ataur77/ecommerce-customer-support`

- Source: Hugging Face
- Format: Parquet
- Size: small
- Use for: extra route examples and customer support utterances
- Priority: medium
- Download method: script download

```bash
export HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/download_raw_datasets.py --dataset Ataur77/ecommerce-customer-support --output data/raw/support_qa/ataur77_ecommerce_customer_support
```

## 4. Optional / Manual Review Datasets

### `Venkatrajan247/ecommerce-customer-support-conversations`

- Source: Hugging Face
- Size: very small
- License: listed as `llama3.3`
- Recommendation: do not use as a default source until license suitability is confirmed.

## 5. Structured Business Data

The MVP still needs structured business data for orders, shipments, refunds, and tickets.

Recommended approach:

1. Use a public webshop / PostgreSQL sample database as raw structured seed if available.
2. If the sample database is inconvenient to restore, generate a synthetic but internally consistent seed dataset.
3. Store generated business data under `data/processed/db_seed/`.

Candidate GitHub source:

```bash
git clone https://gh.llkk.cc/https://github.com/JannikArndt/PostgreSQLSampleDatabase.git data/raw/webshop/PostgreSQLSampleDatabase
```

If this repository is unavailable, use a local synthetic generator in the next iteration instead of blocking the MVP.

## 6. Self-Authored Chinese Policy Corpus

Public datasets are mostly English. The MVP needs Chinese policy docs because the product scenario is Chinese e-commerce customer support.

Create self-authored policy documents for:

- refund timeline
- return eligibility
- shipping delay handling
- damaged / wrong / missing item handling
- invoice rules
- coupon and promotion constraints
- manual escalation criteria

Target initial volume:

- 30 to 50 Chinese policy documents
- 100 to 200 FAQ-style Chinese Q&A pairs derived from those policies

These should be stored in `data/raw/faq/self_authored_zh/` first, then normalized into `data/processed/knowledge_base/knowledge_base.v1.jsonl`.

## 7. Normalization Rules

### `knowledge_base`

Required fields:

- `doc_id`
- `doc_type`
- `title`
- `content`
- `category`
- `language`
- `source`
- `version`

### `conversation_cases`

Required fields:

- `case_id`
- `intent`
- `risk_level`
- `turns`
- `expected_action`

### `tool_eval`

Required fields:

- `case_id`
- `query`
- `expected_tool`
- `expected_params`
- `expected_result_type`

## 8. First Corpus Milestone

The first useful milestone should produce:

- 150 to 300 normalized FAQ / policy documents
- 200 to 500 conversation cases
- 50 to 100 tool evaluation cases
- a small synthetic DB seed aligned with tool examples

This is enough to start implementing FAQ retrieval, router tests, slot extraction tests, and tool-call evaluation.
