
from google import genai
from google.genai import types
from dotenv import load_dotenv
from pathlib import Path
import mimetypes
import os
from pydantic import BaseModel
import json
import pandas as pd

# Load API key
load_dotenv()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.8-flash"

# Extraction instructions
prompt ="""
You are an engineering document extraction assistant.

Analyze the provided engineering document.

1. Identify the document type using snake_case.
2. Extract all relevant labelled fields.
3. Use descriptive snake_case field names.
4. Expand abbreviated field names where appropriate.
5. Preserve original values in the value field.
6. Return null for blank fields.
7. Mark unreadable values as unreadable.
8. Do not invent information.
9. Extract relevant sketch annotations when present.
10. Avoid duplicating information.

Standardization rules:
- Convert pipe diameters from inches to millimeters.
- Convert lengths and depths from feet to meters.
- Convert dates to YYYY-MM-DD format.
- Preserve electrical units such as V and A.
- Preserve values that do not require conversion.
- Return null for missing or unreadable standardized values.
- Store standardized results in standardized_value.

Follow the provided JSON schema.
"""

class ExtractedField(BaseModel):
    name: str
    value: str | None
    standardized_value: str | None #standardized value for measurements, if applicable

class EngineeringRecord(BaseModel):
    document_type: str
    fields: list[ExtractedField]
    
# Function to extract document information
def extract_document(file_path):

    image_bytes = file_path.read_bytes() #Reads the image as binary data
    mime_type = mimetypes.guess_type(file_path)[0] #Determines whether the image is PNG or JPEG

    
    response = client.models.generate_content(
        model=MODEL,
        contents=[
            prompt,
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type
            )
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=EngineeringRecord
        )
    )

    return EngineeringRecord.model_validate_json(response.text)

# pandas
def export_records(rows):

    # Convert extracted data into a table
    df = pd.DataFrame(rows)

    # Create output folder
    output_folder = Path(__file__).parent / "output"
    output_folder.mkdir(exist_ok=True)

    # Export to Excel
    df.to_excel(
        output_folder / "extracted_records.xlsx",
        index=False
    )

    # Export to CSV
    df.to_csv(
        output_folder / "extracted_records.csv",
        index=False
    )

    print("\nFiles exported successfully!")


# Process all sample documents
samples_folder = Path(__file__).parent / "samples"

all_rows = []

for file in sorted(samples_folder.iterdir()):

    if file.suffix.lower() in [".jpg", ".jpeg", ".png", ".pdf"]:

        print(f"\nProcessing: {file.name}")

        result = extract_document(file)

        print(result.model_dump_json(indent=4))
        print("-" * 50)

        # Convert each extracted field into a row
        for field in result.fields:

            all_rows.append({
                "source_file": file.name,
                "document_type": result.document_type,
                "field_name": field.name,
                "original_value": field.value,
                "standardized_value": field.standardized_value
            })

# Export all extracted records
if all_rows:
    export_records(all_rows)
