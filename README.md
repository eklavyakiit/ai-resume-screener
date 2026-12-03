# AI Resume Screening

> An educational Python prototype for extracting job requirements, parsing resumes into validated structured data, and comparing documented job-related skills using a large language model.

## Overview

Unstructured job descriptions and resumes are difficult to compare consistently because their wording, headings and formatting vary. This project converts both into JSON using an LLM and Pydantic, then requests a structured match report. It is an evidence-review aid, not an autonomous hiring system.

**Stack:** Python 3.11+, Groq API, configurable LLM (default: `openai/gpt-oss-120b`), Pydantic v2, pypdf, python-docx, python-dotenv.

```mermaid
flowchart TD
    A[Job description text] --> B[LLM invocation 1]
    B --> C[Validated JobD JSON]
    D[PDF or DOCX resumes] --> E[Text extraction]
    E --> F[LLM resume extraction]
    F --> G[Validated Resume JSON]
    C --> H[LLM comparison]
    G --> H
    H --> I[MatchResult: score and details]
    I --> J[Human evidence review]
```

## Part 1 â€” Job description schema

`screening/schemas.py` defines `JobD`, which describes the information the model should extract.

| Field | Type | Meaning |
|---|---|---|
| role | string | Position title |
| required_skills | list of strings | Essential technical requirements; preserve alternatives |
| preferred_skills | list of strings | Desirable but optional qualifications |
| minimum_experience | number or null | Explicit minimum years only |
| education_requirements | list of strings | Explicit educational criteria |
| responsibilities | list of strings | Expected activities |

Pydantic's `JobD.model_json_schema()` generates a JSON Schema. This is included in the **system prompt**, which sets the extraction rules: provide actual values, do not invent information, use null for unknown experience, and empty lists for absent list fields. The **user prompt** is "Analyze the following job description:" followed by the document.

The model processes natural language into JSON; JSON mode requests a JSON object but does not ensure the schema is obeyed. Pydantic's `model_validate_json()` checks field types and constraints. Invalid output fails instead of silently becoming a valid record.

Example:
```json
{
  "role": "Junior Backend Engineer",
  "required_skills": ["Python or Go", "SQL"],
  "preferred_skills": ["Docker"],
  "minimum_experience": null,
  "education_requirements": ["Computer science degree"],
  "responsibilities": ["Build REST APIs"]
}
```

The job is extracted once per batch and reused for every resume.

## Part 2 â€” Resume schema

Resumes are represented by two nested Pydantic classes:

- **Experience:** company, role, duration, description, skills_used.
- **Resume:** optional name, email, phone, total_experience_years, and lists of skills, experiences, education, projects and certifications.

`experiences: list[Experience]` allows an arbitrary number of jobs and internships, each represented as its own structured record. Default factories ensure lists are independent per instance.

The resume system prompt instructs the LLM to identify relevant information based on meaning rather than exact headings. An internship under "Work History" and a programming language mentioned inside a project are still relevant. Missing scalar fields become null; missing arrays become [].

Example of a synthetic parsed resume:
```json
{
  "name": "Demo Candidate",
  "email": null,
  "phone": null,
  "total_experience_years": null,
  "skills": ["Go", "SQL", "REST APIs", "Git"],
  "experiences": [],
  "education": ["B.Tech Computer Science (in progress)"],
  "projects": ["Built a Go REST service backed by SQL"],
  "certifications": []
}
```

The output is validated before comparison. Contact fields are excluded from the comparison prompt, although the initial parsing call still receives the raw document.

## Part 3 â€” Resume document reading

`screening/readers.py` dispatches on the file extension:

```python
read_resume(Path("resumes/candidate.pdf"))
```

- PDF: `PdfReader(file_path)` iterates pages and joins extracted text.
- DOCX: `Document(file_path)` collects paragraphs and cells from tables.
- Unsupported extensions are skipped by the batch pipeline.
- Empty documents raise an error. Scanned PDFs require an OCR extension not implemented here.
- Legacy binary DOC files are not supported; convert them to DOCX first.

The reader performs text extraction only. It does not call the LLM or determine whether the applicant is qualified. Complex layouts, images and text order can affect extraction.

## Part 4 â€” Batch processing

Put authorized PDF and DOCX documents in the local `resumes/` directory. The pipeline walks that directory with `Path.iterdir()`, ignores unsupported files and subdirectories, extracts text, parses the resume, then compares it with the single parsed job.

For N valid resumes the normal path uses **1 + 2N LLM calls**: one job extraction, N resume extractions and N comparisons. Delays between calls help moderate request volume but do not guarantee provider rate-limit compliance. The SDK retries certain transient failures; document-level errors are recorded and processing continues. A job-level failure stops the batch.

A result file is written to `outputs/results.json`. Neither candidate documents nor outputs are tracked by Git by default.

## Part 5 â€” Match scoring and result

The comparison receives two JSON objects: the validated job and a contact-redacted resume. The model compares documented skills, gaps, experience and education evidence, then returns:

| Field | Meaning |
|---|---|
| score | LLM-estimated documented fit, constrained to 0â€“100 |
| details.matching_skills | Relevant skills supported by the resume |
| details.missing_important_skills | Skills not documented clearly |
| details.experience_requirement | Met, unknown, not specified, or evidence summary |
| details.education_evidence | Relevant education information |
| details.evidence | Supporting resume claims |
| details.verdict | Short evidence summary for human review |

No embeddings, neural network training, keyword-frequency formula or deterministic weighted algorithm is used. The LLM estimates a percentage based on the prompt and supplied evidence; it is not a calibrated probability or a verified measure of candidate quality. Temperature zero reduces variability but does not guarantee identical answers.

The CLI sorts reports by score to illustrate the prototype's output format. A reviewer should inspect underlying evidence and missing data rather than use the order or score as a hiring cutoff. No automatic acceptance or rejection is implemented.

Example (fictional, manually authored demo output):
```json
{
  "score": 78,
  "details": {
    "matching_skills": ["Go", "SQL", "REST APIs", "Git"],
    "missing_important_skills": ["Data structures not documented"],
    "experience_requirement": "Not specified",
    "education_evidence": "Computer science degree in progress",
    "evidence": ["Built fictional Go REST API backed by SQL"],
    "verdict": "Several requirements are documented; review data structures evidence manually."
  }
}
```

## Repository structure

```text
ai-resume-screener/
|-- .github/workflows/ci.yml
|-- screening/
|   |-- __init__.py
|   |-- schemas.py
|   |-- prompts.py
|   |-- llm.py
|   |-- readers.py
|   `-- pipeline.py
|-- examples/
|   |-- job_description.txt
|   `-- demo_result.json
|-- resumes/.gitkeep
|-- outputs/.gitkeep
|-- tests/test_schemas.py
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- main.py
`-- README.md
```

## Getting started

Run from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS/Linux activate with `source .venv/bin/activate` and copy with `cp .env.example .env`.

Add your own Groq API key to the local .env file. Model availability depends on your Groq account; change GROQ_MODEL if needed. Never paste the key into source code.

Offline demonstration (no dependencies or credentials needed; uses a static fictional report):

```bash
python main.py --demo
```

Live run:

```bash
python main.py --job examples/job_description.txt --resumes resumes --output outputs/results.json
python -m unittest discover -s tests
```

## Security, privacy and limitations

- Every directory's .env and .env.* files are ignored, except the empty .env.example template. Git ignore does not remove secrets already tracked.
- Use synthetic documents for demonstrations. Real resumes can contain sensitive personal information; obtain authorization, minimize data and redact unnecessary information before sending anything to an external model.
- Prompts treat documents as untrusted data, but prompt injection is not fully prevented. Extracted facts and scores must be independently verified.
- Scores may vary by model, job wording, layout and prompt. Missing evidence is not evidence of inability. Bias and inaccurate extraction remain possible.
- Do not use this prototype as an automated employment decision system. Human review must precede any consequential decision.
- No database, web dashboard, OCR, authentication or production deployment is provided. Future extensions could add local parsing, evidence spans, schema retry, privacy controls, and evaluation on synthetic test sets.

## Project status

Educational proof of concept, based on a supplied five-stage design. The demonstration uses fictional data; it is not a claim of production performance.
