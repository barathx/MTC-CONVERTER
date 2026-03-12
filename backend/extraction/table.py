import fitz  # PyMuPDF
import pandas as pd
import io

class TableExtractor:
    def __init__(self):
        pass

    def extract_from_pdf(self, pdf_path):
        doc = fitz.open(pdf_path)
        tables = []
        for page_index in range(len(doc)):
            page = doc[page_index]
            tabs = page.find_tables()
            for tab in tabs:
                df = tab.to_pandas()
                tables.append({
                    "page": page_index + 1,
                    "data": df.to_dict(orient="records"),
                    "columns": df.columns.tolist()
                })
        doc.close()
        return tables

if __name__ == "__main__":
    # Test script
    extractor = TableExtractor()
    print("Table extractor initialized.")
