# Engineering Record Digitizer

An LLM-based proof of concept for automating the extraction, standardization, and storage of information from handwritten engineering records.

## Project Objective

Engineering workflows often require manual transcription of historical records and scanned documents. This project explores how a multimodal large language model can reduce manual data entry by converting unstructured documents into structured, reusable data.

The objective is to demonstrate technical feasibility rather than deliver a fully optimized production system.

## Features

- Document classification and dynamic field extraction using Google Gemini.
- Support for JPG, JPEG, PNG, and PDF inputs.
- Structured JSON output validated using Pydantic.
- Standardization of imperial measurements into metric units and dates into ISO format.
- Preservation of original and standardized values for traceability.
- Automated export to Excel and CSV.
- Accuracy evaluation against a manually verified ground truth dataset.

## Solution Architecture

```mermaid
flowchart TD
    A[Engineering documents: images or PDFs] --> B[Gemini API]
    B --> C[Classification, extraction and standardization]
    C --> D[Pydantic schema validation]
    D --> E[Structured records]
    E --> F[Excel and CSV export]
    F --> G[Accuracy evaluation]
    H[Ground truth dataset] --> G
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and automation |
| Google Gemini API | Multimodal document understanding |
| Pydantic | Structured response schema and validation |
| pandas | Data organization, export and evaluation |
| openpyxl | Excel file generation |
| python-dotenv | API key configuration |

## Design Decisions

**Dynamic extraction:** Instead of hardcoding fields for each document type, the model identifies relevant fields dynamically. This allows different engineering records to be processed using a consistent response structure.

**Structured output:** Pydantic enforces a common JSON structure containing a document type and a list of extracted fields. Schema validation ensures structural consistency but does not guarantee factual accuracy.

**Data traceability:** Both original and standardized values are retained so that conversions can be reviewed against the extracted source information.

**Flexible storage:** Each extracted field is represented as a separate spreadsheet row, allowing records with different fields to share the same output format.

## Getting Started

### 1. Clone the repository

Clone this repository from GitHub and open its directory in a terminal.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the API key

Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey). Create a `.env` file in the project root:

```dotenv
GEMINI_API_KEY=your_api_key_here
```

Never commit API keys or the `.env` file to version control.

### 5. Run the application

Place supported documents in the `samples/` directory and run:

```bash
python main.py
```

The application processes documents and generates `output/extracted_records.xlsx` and `output/extracted_records.csv`.

### 6. Run accuracy evaluation

```bash
python evaluate.py
```

The evaluation script compares the exported CSV against `evaluation/ground_truth.csv` and saves detailed results to `evaluation/evaluation_results.csv`. Update the ground truth dataset when adding documents to the evaluation set.

## Project Structure

```text
Engineering-Record-Digitizer/
├── main.py
├── evaluate.py
├── requirements.txt
├── .gitignore
├── README.md
├── samples/
├── output/
│   ├── extracted_records.xlsx
│   └── extracted_records.csv
└── evaluation/
    ├── ground_truth.csv
    └── evaluation_results.csv
```

## Output Format

| Column | Description |
|---|---|
| source_file | Original document filename |
| document_type | Classified engineering record type |
| field_name | Extracted field identifier |
| original_value | Value extracted from the document |
| standardized_value | Normalized or converted value |

Example conversions:

| Field | Original value | Standardized value |
|---|---|---|
| Pipe diameter | 2 inches | 50.8 mm |
| Pipe length | 14 ft | 4.27 m |
| Cable length | 35 ft | 10.67 m |
| Date | Jan 28, 1971 | 1971-01-28 |

## Accuracy Evaluation

The initial evaluation used two synthetic engineering documents: a handwritten water service record and an AI-generated electrical service card.

| Metric | Correct / Expected | Observed accuracy |
|---|---:|---:|
| Document classification | 2 / 2 | 100% |
| Field extraction | 19 / 19 | 100% |
| Standardized values | 19 / 19 | 100% |

Accuracy is calculated as the number of correctly matched expected results divided by the total number of expected results, multiplied by 100. Comparisons ignore capitalization and surrounding whitespace. The standardized-value metric includes both converted and unchanged values.

These results demonstrate initial feasibility on the evaluated dataset, not guaranteed performance across real-world documents. PDF support was added after this initial evaluation; the reported metrics do not establish PDF extraction accuracy.

## Assumptions and Limitations

- The current schema represents one engineering record per input file.
- Input documents are assumed to be sufficiently legible for extraction.
- Lengths converted to meters are rounded to two decimal places in the evaluation dataset.
- The model is instructed not to invent missing information, but hallucinations and transcription errors remain possible.
- The initial evaluation focuses on expected labeled fields; sketch interpretation, unexpected extra fields, and duplicate predictions are not comprehensively evaluated.
- Equivalent field names or formatting may be penalized by exact-match evaluation.
- LLM outputs may vary across runs and depend on API availability.
- The current dataset is small and synthetic; larger-scale validation is required.
- PDF input is supported, but multi-page files containing multiple independent records require further validation and potentially a revised schema.

## Future Improvements

- Expand testing with diverse, real-world engineering documents and scanned PDFs.
- Improve error handling and introduce human review for uncertain or unreadable fields.
- Implement deterministic measurement conversions and additional data validation.
- Improve extraction of engineering sketches and annotations.
- Support multiple records within a single PDF.
- Integrate with SQL databases and existing engineering workflows.
- Develop a user-friendly upload and review interface.
- Evaluate processing costs, reliability, and time savings at scale.

## Author

Aisha Ahmed — Engineering student
