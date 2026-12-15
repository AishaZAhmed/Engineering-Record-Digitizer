import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent

# Load expected and extracted data
expected = pd.read_csv(
    BASE_DIR / "evaluation" / "ground_truth.csv",
    dtype=str,
    keep_default_na=False
)

actual = pd.read_csv(
    BASE_DIR / "output" / "extracted_records.csv",
    dtype=str,
    keep_default_na=False
)

# Normalize text for comparison
def normalize(value):
    return str(value).strip().lower()


# Compare expected and extracted fields
comparison = expected.merge(
    actual,
    on=["source_file", "field_name"],
    how="left",
    suffixes=("_expected", "_actual"),
    indicator=True
)

# Check original values
comparison["extraction_correct"] = (
    (comparison["_merge"] == "both") &
    (
        comparison["original_value_expected"].apply(normalize)
        ==
        comparison["original_value_actual"].apply(normalize)
    )
)

# Check standardized values
comparison["standardization_correct"] = (
    (comparison["_merge"] == "both") &
    (
        comparison["standardized_value_expected"].apply(normalize)
        ==
        comparison["standardized_value_actual"].apply(normalize)
    )
)

# Calculate field accuracy
total = len(comparison)

extraction_correct = comparison["extraction_correct"].sum()
standardization_correct = comparison["standardization_correct"].sum()

# Evaluate document classification
expected_docs = expected[
    ["source_file", "document_type"]
].drop_duplicates()

actual_docs = actual[
    ["source_file", "document_type"]
].drop_duplicates()

classification = expected_docs.merge(
    actual_docs,
    on="source_file",
    how="left",
    suffixes=("_expected", "_actual")
)

classification_correct = (
    classification["document_type_expected"].apply(normalize)
    ==
    classification["document_type_actual"].apply(normalize)
).sum()

# Display results
print("\n===== ACCURACY EVALUATION =====")

print(f"Documents evaluated: {len(expected_docs)}")
print(f"Fields evaluated: {total}")

print(
    f"Classification accuracy: "
    f"{classification_correct / len(expected_docs):.2%}"
)

print(
    f"Field extraction accuracy: "
    f"{extraction_correct / total:.2%}"
)

print(
    f"Standardization accuracy: "
    f"{standardization_correct / total:.2%}"
)

# Display incorrect or missing fields
errors = comparison[
    ~comparison["extraction_correct"] |
    ~comparison["standardization_correct"]
]

print("\nIncorrect or missing fields:")

if errors.empty:
    print("None")
else:
    print(errors.to_string(index=False))

# Save detailed evaluation results
comparison.to_csv(
    BASE_DIR / "evaluation" / "evaluation_results.csv",
    index=False
)

print("\nEvaluation results saved successfully.")
