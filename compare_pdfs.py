import sys
from pypdf import PdfReader

def extract_text(filename):
    try:
        reader = PdfReader(filename)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error reading {filename}: {e}"

print("--- October_2025_mileage.pdf ---")
print(extract_text("October_2025_mileage.pdf"))
print("\n--- SHEARS_Brendan_Mileage_102025.pdf ---")
print(extract_text("SHEARS_Brendan_Mileage_102025.pdf"))
