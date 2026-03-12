# Product Requirements Document (PRD)

## Project Title
AI-Based Material Test Certificate (MTC) Verification System

## Overview
Manufacturing companies receive Material Test Certificates (MTCs) from multiple suppliers in different PDF formats. Manual verification of these certificates against required standards is time-consuming and prone to errors.

This project aims to develop an AI-powered system that automatically extracts data from MTC PDFs and verifies the information against required standards.

The system will use document processing models such as layout detection, OCR, and table recognition to parse PDF documents and validate extracted data.

## Problem Statement
Manual verification of MTC documents:
- Takes significant time
- Requires domain expertise
- Has high chances of human error
- Involves multiple document formats

## Objectives
1. Automatically extract information from MTC PDFs.
2. Identify tables, text, and formulas inside the certificate.
3. Convert extracted information into structured data.
4. Verify extracted values against required material standards.
5. Generate verification results automatically.

## Key Features

### 1. PDF Document Upload
Users upload MTC certificates in PDF format.

### 2. Layout Detection
Identify different parts of the document such as:
- Tables
- Text blocks
- Images
- Formulas

### 3. OCR (Text Extraction)
Extract textual content from scanned or image-based PDFs.

### 4. Table Extraction
Extract chemical composition and mechanical properties tables.

### 5. Data Structuring
Convert extracted content into structured JSON or database format.

### 6. Standard Verification
Compare extracted values with predefined industry standards.

Example checks:
- Chemical composition limits
- Mechanical properties
- Heat number consistency

### 7. Report Generation
Generate verification reports indicating:
- Pass
- Fail
- Missing values

## Users
- Manufacturing Quality Engineers
- Material Inspectors
- Procurement Teams
- Compliance Officers

## Tech Stack

### Programming Language
Python

### AI / ML Libraries
- PyTorch
- Transformers
- Ultralytics YOLO
- PaddleOCR

### PDF Processing
- PyMuPDF
- PyPDF2

### Backend
- Python (FastAPI or Flask)

### Data Format
- JSON
- CSV

## System Architecture

User Upload → PDF Processing → Layout Detection → OCR/Table Extraction → Data Structuring → MTC Verification Engine → Report Generation

## Expected Output

Example JSON Output:
{
"Material": "AISI 304",
"Heat Number": "12345",
"Chemical Composition": {
"Carbon": 0.08,
"Manganese": 2.00
},
"Verification": "PASS"
}


## Success Metrics
- Extraction accuracy > 90%
- Verification accuracy > 95%
- Processing time < 10 seconds per document

## Future Enhancements
- Support multiple languages
- Integration with ERP systems
- AI-based anomaly detection
- Real-time verification dashboard