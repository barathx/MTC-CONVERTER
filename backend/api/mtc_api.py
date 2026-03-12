from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import shutil
import tempfile
import fitz
import re
import numpy as np
import cv2

router = APIRouter()

def simple_parse_mtc(text, tables):
    """
    Heuristic parser to extract MTC fields from raw text and tables.
    """
    data = {
        "material_grade": "Unknown",
        "heat_number": "Not Found",
        "chemical_composition": {},
        "mechanical_properties": {
            "tensile_strength": 0,
            "yield_strength": 0,
            "elongation": 0
        }
    }

    # Normalize text for easier matching
    clean_text = text.replace('\n', ' ').replace('  ', ' ')

    # 1. Material Grade Extraction
    # Search for common patterns in text
    grade_patterns = [
        r'(?:Material|Grade|TYPE|Spec|Mtl\.?|Standard)\.?\s*[:\-]?\s*([\w\d/\s\-]{3,30})',
        r'(AISI|ASTM|EN|DIN|JIS|SUS)\s*([\w\d/\s\-]{3,20})'
    ]
    for pattern in grade_patterns:
        match = re.search(pattern, clean_text, re.I)
        if match:
            found = match.group(0).strip()
            # Basic validation to avoid matching long sentences
            if len(found) < 40:
                data["material_grade"] = found
                break

    # Fallback to table search for Grade
    if data["material_grade"] == "Unknown":
        for table in tables:
            for row in table['data']:
                for val in row.values():
                    if isinstance(val, str) and 2 < len(val) < 25:
                        val_up = val.upper()
                        if any(k in val_up for k in ["304", "316", "AISI", "ASTM", "S304", "S316"]):
                            data["material_grade"] = val.strip()
                            break

    # 2. Heat Number Extraction
    heat_patterns = [
        r'(?:Heat|Batch|Lot|Charge|Cast|Melt)\s*(?:No\.?|Number|#)?\s*[:\-]?\s*([\w\d\-]+)',
        r'ID\s*[:\-]\s*([\w\d\-]{5,20})'
    ]
    for pattern in heat_patterns:
        match = re.search(pattern, clean_text, re.I)
        if match:
            data["heat_number"] = match.group(1).strip()
            break

    # 3. Chemical Composition
    chem_elements = ["C", "MN", "SI", "P", "S", "CR", "NI", "MO", "CU", "V", "N", "AL", "TI", "CB", "NB"]
    elem_map = {
        "C": "carbon", "MN": "manganese", "SI": "silicon", "P": "phosphorus", 
        "S": "sulfur", "CR": "chromium", "NI": "nickel", "MO": "molybdenum",
        "CU": "copper", "V": "vanadium", "AL": "aluminum"
    }

    # Strategy A: Table Extraction (Structured)
    for table in tables:
        rows = table['data']
        cols = [str(c).upper().strip() for c in table['columns']]
        
        # Check if columns contain elements
        col_indices = {el: i for i, col in enumerate(cols) if any(el == col or col.startswith(el + " ") or col.startswith(el + "(") for el in chem_elements)}
        
        if col_indices:
            for row in rows:
                row_vals = list(row.values())
                for el, idx in col_indices.items():
                    if idx < len(row_vals):
                        try:
                            val_str = str(row_vals[idx]).replace('%', '').strip()
                            nums = re.findall(r"[-+]?\d*\.\d+|\d+", val_str)
                            if nums:
                                key = elem_map.get(el, el.lower())
                                data["chemical_composition"][key] = float(nums[0])
                        except: pass
        else:
            # Check row-based elements
            for row in rows:
                row_vals = list(row.values())
                for i, v in enumerate(row_vals):
                    v_up = str(v).upper().strip()
                    if v_up in chem_elements and i + 1 < len(row_vals):
                         try:
                            nums = re.findall(r"[-+]?\d*\.\d+|\d+", str(row_vals[i+1]))
                            if nums:
                                key = elem_map.get(v_up, v_up.lower())
                                data["chemical_composition"][key] = float(nums[0])
                         except: pass

    # Strategy B: Regex fallback for text-based elements if table failed
    if not data["chemical_composition"]:
        for el in chem_elements:
            # Look for "C : 0.04" or "C=0.04" or "C 0.04"
            match = re.search(fr'\b{el}\b\s*[:=]?\s*(\d*\.\d+|\d+)', clean_text, re.I)
            if match:
                key = elem_map.get(el, el.lower())
                data["chemical_composition"][key] = float(match.group(1))

    # 4. Mechanical Properties
    mechanical_keywords = {
        "tensile_strength": ["TENSILE", "U.T.S", "TS", "UTS", "RM"],
        "yield_strength": ["YIELD", "Y.S", "0.2%", "PROOF", "RP0.2", "RP 0.2"],
        "elongation": ["ELONGATION", "ELONG", "EL%", "EL.", "A5", "A %"]
    }
    
    # Try all tables first
    for table in tables:
        for row in table['data']:
            row_vals = [str(v).upper() for v in row.values()]
            for prop, keys in mechanical_keywords.items():
                if data["mechanical_properties"][prop] != 0: continue
                
                for k in keys:
                    if any(k in v for v in row_vals):
                        # Look for a number near the keyword in the same row
                        for v in row.values():
                            try:
                                nums = re.findall(r"(\d+(?:\.\d+)?)", str(v))
                                if nums:
                                    # Take the first plausible number (e.g. > 10 for strength, < 100 for elongation)
                                    val = float(nums[0])
                                    if prop == "elongation" and 5 < val < 80:
                                        data["mechanical_properties"][prop] = val
                                    elif prop != "elongation" and val > 50:
                                        data["mechanical_properties"][prop] = val
                            except: pass

    # Regex fallback for text-based mechanical properties
    for prop, keys in mechanical_keywords.items():
        if data["mechanical_properties"][prop] == 0:
            for k in keys:
                # Look for "Yield Strength : 450"
                match = re.search(fr'{k}\s*[:\-]?\s*(\d+(?:\.\d+)?)', clean_text, re.I)
                if match:
                    data["mechanical_properties"][prop] = float(match.group(1))
                    break

    return data

@router.post("/process-mtc")
async def process_mtc(file: UploadFile = File(...)):
    print(f"DEBUG: Processing file: {file.filename}")
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, file.filename)
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        print("STAGE 1: Importing components")
        from backend.extraction.table import TableExtractor
        from backend.verification.engine import VerificationEngine
        from backend.extraction.ocr import OCRExtractor
        
        print("STAGE 2: Initializing components")
        table_extractor = TableExtractor()
        verifier = VerificationEngine()
        ocr_extractor = OCRExtractor()

        # 1. Extract Raw Data
        print("STAGE 3: Extracting tables")
        tables = table_extractor.extract_from_pdf(temp_path)
        print(f"DEBUG: Tables found: {len(tables)}")
        
        # Extract Full Text via PyMuPDF
        print("STAGE 4: Extracting text via Fitz")
        doc = fitz.open(temp_path)
        full_text = ""
        for page in doc:
            full_text += page.get_text()
        
        print(f"DEBUG: Text extracted (Fitz): {len(full_text)} chars")

        # OCR FALLBACK: If text is very sparse, it might be a scanned document
        if len(full_text.strip()) < 100:
            print("STAGE 4b: Text sparse - Triggering OCR Fallback")
            if ocr_extractor.available:
                try:
                    ocr_text_blocks = []
                    for i in range(len(doc)):
                        page = doc[i]
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # High res for OCR
                        img_data = pix.tobytes("png")
                        
                        # Convert to format PaddleOCR expects (numpy array)
                        nparr = np.frombuffer(img_data, np.uint8)
                        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                        
                        print(f"Running OCR on page {i+1}...")
                        results = ocr_extractor.extract_text(img)
                        for res in results:
                            ocr_text_blocks.append(res['text'])
                    
                    full_text = "\n".join(ocr_text_blocks)
                    print(f"DEBUG: OCR Extraction complete. {len(full_text)} chars found.")
                except Exception as ocr_err:
                    print(f"CRITICAL ERROR in PaddleOCR: {ocr_err}")
                    import traceback
                    traceback.print_exc()
            else:
                print("WARNING: OCR requested but extractor not available.")
        
        # 2. Dynamic Parsing
        print("STAGE 5: Dynamic parsing")
        extracted_data = simple_parse_mtc(full_text, tables)
        print(f"DEBUG: Extracted Data: {extracted_data}")

        # 3. Verify
        print("STAGE 6: Verifying data")
        verification_result = verifier.verify(extracted_data)

        print("STAGE 7: Success")
        return {
            "extracted_data": extracted_data,
            "verification": verification_result,
            "raw_tables": tables or []
        }

    except Exception as e:
        import traceback
        print(f"Processing Error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if 'doc' in locals() and doc:
            try:
                if not doc.is_closed:
                    doc.close()
                print("DEBUG: PyMuPDF document closed successfully.")
            except Exception as e:
                print(f"DEBUG: Error closing PyMuPDF document: {e}")
        
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                print(f"DEBUG: Temporary file {temp_path} removed.")
            except Exception as e:
                print(f"Warning: Could not delete temp file {temp_path}: {e}")
