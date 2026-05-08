# Corpus Inventory

Last updated: 2026-05-08

This file records raw datasets downloaded for the E-commerce Customer Support Agent corpus.

## Downloaded Raw Datasets

| Purpose | Dataset | Source | Local path | Status |
| --- | --- | --- | --- | --- |
| FAQ / policy cold start | `dltdojo/ecommerce-faq-chatbot-dataset` | Hugging Face | `data/raw/faq/dltdojo_ecommerce_faq` | downloaded |
| Customer support QA | `rjac/e-commerce-customer-support-qa` | Hugging Face | `data/raw/support_qa/rjac_ecommerce_customer_support_qa` | downloaded |
| Retail ecommerce chatbot data | `bitext/Bitext-retail-ecommerce-llm-chatbot-training-dataset` | Hugging Face | `data/raw/support_qa/bitext_retail_ecommerce` | downloaded |
| Customer support examples | `Ataur77/ecommerce-customer-support` | Hugging Face | `data/raw/support_qa/ataur77_ecommerce_customer_support` | downloaded |
| Tool / routing examples | `rescommons/Full-Ecom-Chatbot-Dataset` | Hugging Face | `data/raw/tool_eval/rescommons_full_ecom_chatbot` | downloaded |
| Structured webshop sample | `JannikArndt/PostgreSQLSampleDatabase` | GitHub | `data/raw/webshop/PostgreSQLSampleDatabase` | cloned |

## Current Raw Data Size

Approximate sizes on the remote server:

- `data/raw/faq`: 56 KB
- `data/raw/support_qa`: 46 MB
- `data/raw/tool_eval`: 71 MB
- `data/raw/webshop`: 23 MB

Total raw data size is about 140 MB.

## Download Commands Used

Hugging Face downloads used the mirror endpoint:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

GitHub clone used the proxy URL format:

```bash
git clone https://gh.llkk.cc/https://github.com/JannikArndt/PostgreSQLSampleDatabase.git data/raw/webshop/PostgreSQLSampleDatabase
```

## Next Step

The next corpus task is to inspect raw schemas and implement normalization scripts that produce:

- `data/processed/knowledge_base/knowledge_base.v1.jsonl`
- `data/processed/conversation_cases/conversation_cases.v1.jsonl`
- `data/processed/tool_eval/tool_eval.v1.jsonl`
- `data/processed/db_seed/*.csv`

## Normalization Script

The corpus normalization entrypoint is:

```bash
uv run python scripts/normalize_corpus.py
```

It currently normalizes:

- `dltdojo` FAQ rows into `knowledge_base`
- `rjac` QA summaries into `knowledge_base`
- selected `bitext` rows into `knowledge_base`
- `rjac` conversations into `conversation_cases`
- `Ataur77` complaint rows into `conversation_cases`
- selected `rescommons` tool-call rows into `tool_eval`

## Normalized Corpus Outputs

Generated with:

```bash
uv run python scripts/normalize_corpus.py
```

Current output files:

| Output | Records | Size | Notes |
| --- | ---: | ---: | --- |
| `data/processed/knowledge_base/knowledge_base.v1.jsonl` | 4,965 | 8.5 MB | FAQ / support QA / selected ecommerce policy-like rows |
| `data/processed/conversation_cases/conversation_cases.v1.jsonl` | 1,000 | 1.4 MB | Conversation and complaint cases for routing / slot tests |
| `data/processed/tool_eval/tool_eval.v1.jsonl` | 400 | 208 KB | Tool selection and parameter extraction evaluation rows |

Current `tool_eval` distribution:

| Expected tool | Rows |
| --- | ---: |
| `get_order_status` | 110 |
| `get_refund_status` | 103 |
| `create_support_ticket` | 94 |
| `get_shipping_status` | 51 |
| `search_policy_docs` | 42 |

Current `knowledge_base` category distribution:

| Category | Rows |
| --- | ---: |
| `order` | 2,102 |
| `shipping` | 1,513 |
| `refund` | 648 |
| `general` | 352 |
| `account` | 264 |
| `after_sales` | 56 |
| `payment` | 30 |

Current `conversation_cases` intent distribution:

| Intent | Rows |
| --- | ---: |
| `other` | 337 |
| `shipping_status` | 256 |
| `refund_return` | 201 |
| `faq_policy` | 120 |
| `order_status` | 86 |
