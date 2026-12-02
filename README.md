# Cognitive Multimodal Document Processing System

**An intelligent document processing application that extracts, analyzes, and understands information from PDFs and images using OCR, text processing, and rule-based intelligence.**

## Overview

The Cognitive Multimodal Document Processing System is a Python-based application designed to simplify the processing of business documents.

Documents such as invoices, receipts, service requests, and reports often contain important information in different formats and layouts. Manually reviewing these documents can be time-consuming.

This project provides an integrated solution that accepts digital PDFs, scanned PDFs, and image documents, extracts their contents, identifies meaningful information, generates summaries, and answers questions based on the uploaded document.

The application combines document processing, Optical Character Recognition (OCR), information extraction, table extraction, text summarization, and document-based question answering in a Streamlit interface.

## Key Features

### 1. Multiformat Document Upload
- Upload PDF documents.
- Support JPG, JPEG, and PNG images.
- Validate uploaded files.
- Handle invalid and unsupported documents.

### 2. Digital PDF Text Extraction
- Extract text from digitally generated PDFs.
- Process document pages individually.
- Preserve extracted text for downstream processing.

### 3. Optical Character Recognition (OCR)
- Recognize text from scanned PDFs and images.
- Use Tesseract OCR through Python.
- Apply image preprocessing to improve OCR readability.
- Use OCR as a fallback when a PDF does not contain usable digital text.

### 4. Document Classification
- Identify document types using rule-based classification.
- Recognize supported business document categories.
- Use document text and classification evidence to determine the document type.

### 5. Intelligent Information Extraction
- Extract relevant fields using Python and regular expressions.
- Identify available document IDs, names, dates, contact details, and financial information.
- Support document-specific extraction rules.
- Handle missing information without inventing values.

### 6. Table Extraction
- Extract tabular information from supported PDF documents.
- Organize extracted rows and columns.
- Display available table data in a structured format.

### 7. Document Summarization
- Generate concise document summaries using local text-processing techniques.
- Highlight important document information.
- Include relevant fields, dates, service details, and financial information when available.

### 8. Document-Based Question Answering
- Ask questions about an uploaded document.
- Retrieve answers from extracted structured information.
- Search relevant document text when a structured field is unavailable.
- Clearly indicate when requested information cannot be found.

### 9. Structured Output and Downloads
- Generate structured JSON information.
- Download extracted document information.
- Download extracted text as a TXT file.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| PyMuPDF | Digital PDF text extraction |
| Tesseract OCR | Optical character recognition |
| pytesseract | Python integration for Tesseract |
| OpenCV | Image preprocessing |
| Pillow | Image handling |
| pdfplumber | PDF table extraction |
| Pandas | Structured data processing |
| Regular Expressions | Rule-based information extraction |
| Git and GitHub | Version control and project hosting |

**Development approach:** Local processing using open-source Python libraries. No paid API or GPU is required for the implemented workflow.

## Application Workflow

The application follows a document-processing pipeline:

1. **Upload:** The user uploads a PDF or image document.
2. **Validation:** The application checks the file format and validity.
3. **Text Extraction:** Digital PDF text is extracted directly.
4. **OCR Processing:** Scanned PDFs and images are processed using OCR when required.
5. **Classification:** The extracted content is analyzed to identify the document type.
6. **Information Extraction:** Relevant fields are identified and structured.
7. **Table Extraction:** Available tables are extracted from supported PDFs.
8. **Summarization:** Important document information is summarized.
9. **Question Answering:** Questions are answered using information from the uploaded document.
10. **Export:** Structured information and extracted text can be downloaded.

## Project Architecture

The project follows a modular architecture, separating document processing, extraction, analysis, and application functionality.

```text
Cognitive-Multimodal-Document-Processing/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── src/
│   ├── document_loader.py
│   ├── pdf_processor.py
│   ├── ocr_engine.py
│   ├── image_processor.py
│   ├── information_extractor.py
│   ├── table_extractor.py
│   ├── summarizer.py
│   ├── question_answering.py
│   └── suggested_questions.py
│
├── data/
│   └── sample_documents/
│
├── assets/
│   └── screenshots/
│
└── tests/
    └── test_extraction.py
```

*Note: This is the intended project organization. Adjust the tree to match the actual files and folders in the published repository.*

## Installation and Setup

### Prerequisites

- Python 3.10 or later (use a version supported by the installed dependencies).
- Tesseract OCR.
- Git.
- Windows, Linux, or macOS.

### 1. Clone the repository

```bash
git clone https://github.com/Chandana-Kotakonda/Cognitive-Multimodal-Document-Processing.git
```

### 2. Navigate to the project directory

```bash
cd Cognitive-Multimodal-Document-Processing
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Upgrade pip

```bash
python -m pip install --upgrade pip
```

### 5. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 6. Install Tesseract OCR

Install Tesseract OCR separately and ensure that the English language data is available.

On Windows, configure the Tesseract executable path if it is not automatically detected by the application.

### 7. Run the application

```bash
streamlit run app.py
```

The application will open in your default web browser.

## Question Answering Approach

The question-answering component uses a lightweight, document-grounded approach rather than depending on an external large language model.

It combines:

- Question keyword identification.
- Structured field lookup.
- Relevant document text retrieval.
- Rule-based answer generation.
- Missing-information handling.

For example:

**Question:** What is the asset ID?

**Answer:** IMG-44A-9921

If the requested information is not present in the document, the application returns an unavailable response instead of generating an unsupported answer.

## Design

The Streamlit interface follows a professional SaaS-inspired design using a consistent colour palette:

- Platinum
- Midnight Blue
- Silver
- White

The interface organizes document upload, extracted information, table extraction, summarization, question answering, and downloads into separate sections.

## Testing and Validation

The project should be evaluated using different document types and quality levels.

| Test case | Validation objective |
|---|---|
| Digital PDF | Verify text extraction |
| Scanned PDF | Verify OCR processing |
| JPG image | Verify image OCR |
| PNG image | Verify image OCR |
| PDF containing tables | Verify table extraction |
| Document with missing fields | Verify missing-value handling |
| Invalid document | Verify error handling |
| Multiple-page PDF | Verify page-level processing |
| Unavailable question | Verify grounded answer handling |

Extraction results should be compared against manually verified expected values. Accuracy should be reported only after testing a representative collection of documents.

## Limitations

- OCR accuracy depends on image resolution, document quality, and text clarity.
- Rule-based extraction may not recognize every document layout.
- Complex or irregular tables may not be extracted perfectly.
- Summarization quality depends on the extracted text and implemented rules.
- Question answering is limited to information available in the uploaded document.
- The application is not a universal document understanding system.

## Future Enhancements

- Support for additional business document categories.
- Improved extraction from complex table layouts.
- More comprehensive automated testing.
- Field-level accuracy measurement across document datasets.
- Enhanced handling of multilingual documents.
- Improved document-layout understanding.

## Author

**Chandana Kotakonda**

GitHub: [Chandana-Kotakonda](https://github.com/Chandana-Kotakonda)

