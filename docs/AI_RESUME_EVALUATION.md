# AI Resume Parsing & Skill Analysis Documentation

## Inputs & Outputs

- **Inputs**: Binary `.pdf` / `.docx` streams (validated for magic headers and <=10 MB) and optional per-tenant custom skill aliases.
- **Outputs**: Extracted normalized skills (`name`, `skill_type`, `confidence`, `extractor_backend`), highest educational qualification, estimated years of experience, and employee/department skill gap scores.

## Evaluation Methodology

`ai_engine/resume_parser/evaluator.py` computes micro-averaged **Precision**, **Recall**, and **F1-score** on labeled synthetic benchmark resumes (`SYNTHETIC_RESUME_BENCHMARK`).

## Limitations

- Scanned image-only PDFs without embedded text yield empty extraction warnings and require manual entry.
- Deterministic baseline matchers rely on canonical taxonomy + alias dictionaries; domain-specific acronyms should be added to the organization's skill catalog `aliases` list.
- Extracted resume fields always pass through human verification before modifying employee records.
