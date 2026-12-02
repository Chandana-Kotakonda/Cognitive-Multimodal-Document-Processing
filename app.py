import streamlit as st
from PIL import Image
import tempfile
import os
import json

from src.document_loader import validate_document
from src.pdf_processor import extract_text_from_pdf
from src.ocr_engine import extract_text_from_image
from src.information_extractor import (
    extract_invoice_information,
    extract_document_information
)
from src.table_extractor import extract_tables_from_pdf
from src.summarizer import summarize_document
from src.question_answering import answer_document_question
from src.suggested_questions import generate_suggested_questions


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Cognitive Document Intelligence",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# GLOBAL DESIGN SYSTEM
# ==========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --platinum: #F5F6F8;
    --white: #FFFFFF;
    --midnight: #172338;
    --midnight-light: #24344E;
    --steel: #526B91;
    --steel-light: #E9EEF5;
    --silver: #CBD3DF;
    --border: #E1E5EB;
    --text-primary: #202B3D;
    --text-secondary: #697587;
    --success: #34765A;
    --warning: #A77A36;
    --danger: #A64F56;
}

/* Application surfaces and full-width workspace */
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: var(--platinum) !important;
    color: var(--text-primary) !important;
    font-family: "Inter", "Segoe UI", sans-serif !important;
}
[data-testid="stHeader"] {
    background: var(--platinum) !important;
    border-bottom: 1px solid var(--border);
    box-shadow: none !important;
}
[data-testid="stToolbar"] {
    background: transparent !important;
}
[data-testid="stDecoration"] {
    background: var(--steel) !important;
}
[data-testid="stMainBlockContainer"],
.block-container {
    width: 100% !important;
    max-width: none !important;
    padding: 2rem clamp(1.5rem, 3.2vw, 3.5rem) 3.5rem !important;
}

/* Typography */
h1, h2, h3, h4 {
    color: var(--midnight) !important;
    font-family: "Manrope", "Inter", "Segoe UI", sans-serif !important;
}
h1 {
    font-size: clamp(1.8rem, 2.2vw, 2.25rem) !important;
    font-weight: 800 !important;
    letter-spacing: -1.1px !important;
    line-height: 1.2 !important;
    margin-bottom: .55rem !important;
}
h2 {
    font-size: 1.35rem !important;
    font-weight: 750 !important;
    letter-spacing: -.45px !important;
}
h3 {
    font-size: 1.05rem !important;
    font-weight: 700 !important;
}
p, li {
    color: var(--text-primary);
    font-size: 14px;
    line-height: 1.7;
}
[data-testid="stCaptionContainer"] {
    color: var(--text-secondary) !important;
    font-size: 12px !important;
    line-height: 1.6;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--midnight) !important;
    border-right: 1px solid #263650;
}
[data-testid="stSidebar"] > div:first-child {
    background: var(--midnight) !important;
    padding: 1.65rem 1rem 1.5rem;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown {
    color: #C1CBD9 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    font-size: 13px !important;
    font-weight: 550 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
    gap: 7px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 7px 9px;
    border-radius: 8px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #24344E;
}
[data-testid="stSidebar"] hr {
    border-color: #34445C !important;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #9EACC0 !important;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: var(--midnight) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--midnight) !important;
    border-radius: 9px !important;
    min-height: 42px;
    padding: .55rem 1.15rem;
    font-family: "Inter", sans-serif;
    font-size: 13px;
    font-weight: 650;
    transition: background .18s ease, border-color .18s ease, transform .18s ease;
}
.stButton > button:hover,
.stDownloadButton > button:hover {
    background: var(--steel) !important;
    border-color: var(--steel) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
}
.stButton > button:focus,
.stDownloadButton > button:focus {
    box-shadow: 0 0 0 3px rgba(82, 107, 145, .18) !important;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    background: var(--white) !important;
    color: var(--text-primary) !important;
    border-radius: 8px !important;
    font-family: "Inter", sans-serif;
    font-size: 14px;
}
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    border: 1px solid var(--silver) !important;
}
.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: var(--steel) !important;
    box-shadow: 0 0 0 2px rgba(82, 107, 145, .12) !important;
}
.stTextInput label,
.stTextArea label,
.stFileUploader label {
    color: var(--text-primary) !important;
    font-size: 13px !important;
    font-weight: 650 !important;
}

/* Upload area */
[data-testid="stFileUploader"] {
    background: var(--white);
    border: 1px dashed #AAB8CA;
    border-radius: 12px;
    padding: 1rem;
}
[data-testid="stFileUploader"] section {
    background: var(--white);
}

/* Metric cards */
[data-testid="stMetric"] {
    background: var(--white);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 3px 12px rgba(23, 35, 56, .045);
}
[data-testid="stMetricLabel"] {
    color: var(--text-secondary) !important;
    font-size: 12px !important;
    font-weight: 650 !important;
}
[data-testid="stMetricValue"] {
    color: var(--midnight) !important;
    font-size: clamp(1.35rem, 1.8vw, 1.8rem) !important;
    font-weight: 800 !important;
    letter-spacing: -.6px;
    overflow-wrap: anywhere;
}

/* Tables, alerts and expanders */
[data-testid="stDataFrame"] {
    background: var(--white);
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
}
[data-testid="stAlert"] {
    border-radius: 9px;
    font-size: 13px;
}
[data-testid="stExpander"] {
    background: var(--white);
    border: 1px solid var(--border);
    border-radius: 10px;
}
hr {
    border-color: var(--border) !important;
    margin-top: 1.5rem;
    margin-bottom: 1.5rem;
}

/* Reusable visual components */
.brand-title {
    color: #FFFFFF;
    font-family: "Manrope", "Inter", sans-serif;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: -.55px;
    line-height: 1.4;
}
.brand-subtitle {
    color: #AAB8CA;
    font-size: 10px;
    line-height: 1.6;
    margin-top: 5px;
    letter-spacing: .75px;
}
.eyebrow, .page-kicker {
    color: var(--steel);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.55px;
    text-transform: uppercase;
    margin-bottom: 10px;
}
.page-description {
    color: var(--text-secondary);
    font-size: 14px;
    line-height: 1.7;
    margin-bottom: 22px;
    max-width: 980px;
}
.accent-line {
    width: 44px;
    height: 3px;
    background: var(--steel);
    border-radius: 4px;
    margin: 13px 0 24px;
}
.content-card {
    height: calc(100% - 12px);
    background: var(--white);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 21px;
    margin-bottom: 12px;
    box-shadow: 0 3px 12px rgba(23, 35, 56, .035);
}
.card-heading {
    color: var(--midnight);
    font-size: 15px;
    font-weight: 750;
    margin-bottom: 7px;
}
.card-description {
    color: var(--text-secondary);
    font-size: 13px;
    line-height: 1.65;
}

/* Responsive spacing */
@media (max-width: 900px) {
    [data-testid="stMainBlockContainer"],
    .block-container {
        padding: 1.5rem 1.25rem 2.5rem !important;
    }
}
@media (max-width: 640px) {
    h1 { font-size: 1.65rem !important; }
    h2 { font-size: 1.2rem !important; }
    [data-testid="stSidebar"] > div:first-child {
        padding: 1.2rem .8rem;
    }
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# APPLICATION STATE
# ==========================================================

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "document_name" not in st.session_state:
    st.session_state.document_name = ""

if "processing_method" not in st.session_state:
    st.session_state.processing_method = ""


# ==========================================================
# REUSABLE PAGE HEADER
# ==========================================================

def page_header(title, description, eyebrow="DOCUMENT WORKSPACE"):

    st.markdown(
        f'<div class="eyebrow">{eyebrow}</div>',
        unsafe_allow_html=True
    )

    st.title(title)

    st.markdown(
        f'<div class="page-description">{description}</div>',
        unsafe_allow_html=True
    )


# ==========================================================
# SIDEBAR NAVIGATION
# ==========================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand-title">◆ Cognitive AI</div>
        <div class="brand-subtitle">
            MULTIMODAL DOCUMENT INTELLIGENCE
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        '<div class="page-kicker">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    page = st.radio(
        "Navigation",
        [
            "Home",
            "Upload & Process",
            "Extracted Information",
            "Table Extraction",
            "Document Summary",
            "Ask Questions",
            "Downloads"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("Document Intelligence Platform")
    st.caption("PDF  ·  JPG  ·  JPEG  ·  PNG")


# ==========================================================
# HOME PAGE
# ==========================================================

if page == "Home":

    st.markdown(
        '<div class="eyebrow">INTELLIGENT DOCUMENT WORKSPACE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="
            color:#172338;
            font-family:'Manrope','Inter','Segoe UI',sans-serif;
            font-size:34px;
            font-weight:750;
            letter-spacing:-1.1px;
            line-height:1.25;
            margin-bottom:12px;">
            Cognitive Multimodal<br>
            Document Processing System
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="page-description">
            Transform documents into structured, searchable,
            and meaningful information through intelligent processing.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown('<div class="accent-line"></div>', unsafe_allow_html=True)

    st.subheader("Platform Overview")

    st.write(
        """
        A document intelligence platform designed to process invoices,
        receipts, and business documents using text extraction, OCR,
        structured information extraction, table extraction,
        summarization, and document-based question answering.
        """
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Core Modules", "8")

    with col2:
        st.metric("Supported Formats", "PDF, JPG, PNG")

    st.divider()

    st.subheader("Platform Capabilities")

    features = [
        (
            "01",
            "Document Upload & Validation",
            "Upload documents and validate supported file formats."
        ),
        (
            "02",
            "PDF Text Extraction",
            "Extract text from digitally generated PDF documents."
        ),
        (
            "03",
            "Image & Scanned PDF OCR",
            "Recognize text from images and scanned documents."
        ),
        (
            "04",
            "Information Extraction",
            "Identify document types and extract important fields."
        ),
        (
            "05",
            "PDF Table Extraction",
            "Retrieve structured tables from PDF documents."
        ),
        (
            "06",
            "Document Summarization",
            "Generate concise summaries from document content."
        ),
        (
            "07",
            "Document Question Answering",
            "Ask questions and retrieve relevant document information."
        ),
        (
            "08",
            "Document Export",
            "Export extracted information in JSON and TXT formats."
        )
    ]

    for i in range(0, len(features), 2):

        col1, col2 = st.columns(2)

        for column, feature in zip(
            [col1, col2],
            features[i:i + 2]
        ):

            with column:

                st.markdown(
                    f"""
                    <div class="content-card">
                        <div style="
                            color:#526B91;
                            font-size:11px;
                            font-weight:750;
                            letter-spacing:1px;
                            margin-bottom:10px;">
                            MODULE {feature[0]}
                        </div>
                        <div class="card-heading">
                            {feature[1]}
                        </div>
                        <div class="card-description">
                            {feature[2]}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )


# ==========================================================
# UPLOAD & PROCESS PAGE
# ==========================================================

elif page == "Upload & Process":

    page_header(
        "Upload & Process Documents",
        "Upload an invoice, receipt, or business document to extract its content."
    )

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["pdf", "jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        st.session_state.uploaded_file = uploaded_file

        st.subheader("File Information")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("File Name", uploaded_file.name)

        with col2:
            st.metric(
                "File Size",
                f"{uploaded_file.size / 1024:.2f} KB"
            )

        validation = validate_document(
            uploaded_file.name,
            uploaded_file.size
        )

        if not validation["valid"]:

            st.error(validation["message"])

        else:

            st.success(validation["message"])

            if st.button(
                "Process Document",
                type="primary",
                use_container_width=True
            ):

                with st.spinner("Processing your document..."):

                    document_text = ""
                    extraction_method = ""

                    if validation["file_type"] == ".pdf":

                        temp_path = None

                        try:

                            with tempfile.NamedTemporaryFile(
                                delete=False,
                                suffix=".pdf"
                            ) as temp_file:

                                temp_file.write(uploaded_file.getvalue())
                                temp_path = temp_file.name

                            result = extract_text_from_pdf(temp_path)

                        finally:

                            if temp_path and os.path.exists(temp_path):
                                os.remove(temp_path)

                        if result["success"]:

                            document_text = result["full_text"]
                            extraction_method = result["extraction_method"]

                        else:

                            st.error(result["message"])

                    else:

                        image = Image.open(uploaded_file).convert("RGB")

                        result = extract_text_from_image(image)

                        if result["success"]:

                            document_text = result["text"]
                            extraction_method = "Image OCR"

                        else:

                            st.error(result["message"])

                    if document_text:

                        st.session_state.document_text = document_text
                        st.session_state.document_name = uploaded_file.name
                        st.session_state.processing_method = extraction_method

                        st.success("Document processed successfully!")

    # PROCESSING RESULTS

    if st.session_state.document_text:

        st.divider()

        st.subheader("Processing Results")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Processed Document",
                st.session_state.document_name
            )

        with col2:
            st.metric(
                "Extraction Method",
                st.session_state.processing_method
            )

        st.subheader("Extracted Document Content")

        st.text_area(
            "Document content",
            value=st.session_state.document_text,
            height=350
        )


# ==========================================================
# EXTRACTED INFORMATION PAGE
# ==========================================================

elif page == "Extracted Information":

    page_header(
        "Extracted Document Information",
        "Review structured information automatically identified from your document."
    )

    document_text = st.session_state.document_text

    if document_text:

        document_result = extract_document_information(document_text)

        extracted_information = document_result.get(
            "extracted_information", {}
        )

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Document Type**")

            st.markdown(
                f"""
                <div class="content-card">
                    <div class="card-heading">
                        {document_result.get('document_type', 'Unknown')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:

            st.markdown("**Document Category**")

            st.markdown(
                f"""
                <div class="content-card">
                    <div class="card-heading">
                        {document_result.get('document_category', 'Unknown')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.divider()

        st.subheader("Identified Information")

        available_fields = [
            (field, value)
            for field, value in extracted_information.items()
            if value is not None and str(value).strip()
        ]

        if available_fields:

            col1, col2 = st.columns(2)

            for index, (field, value) in enumerate(available_fields):

                column = col1 if index % 2 == 0 else col2

                with column:

                    label = field.replace("_", " ").title()

                    st.text_input(
                        label,
                        value=str(value),
                        disabled=True,
                        key=f"extracted_{field}"
                    )

        else:

            st.info(
                "No structured information was identified in this document."
            )

    else:

        st.warning("Please upload and process a document first.")


# ==========================================================
# TABLE EXTRACTION PAGE
# ==========================================================

elif page == "Table Extraction":

    page_header(
        "PDF Table Extraction",
        "Extract and review structured tables from your uploaded PDF documents."
    )

    if st.session_state.document_text:

        uploaded_file = st.session_state.get("uploaded_file")

        if uploaded_file is None:

            st.warning("Please upload a PDF document first.")

        elif not uploaded_file.name.lower().endswith(".pdf"):

            st.warning(
                "Table extraction currently supports PDF documents only."
            )

        else:

            if st.button(
                "Extract Tables",
                type="primary",
                use_container_width=True
            ):

                temp_path = None

                try:

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=".pdf"
                    ) as temp_file:

                        temp_file.write(uploaded_file.getvalue())
                        temp_path = temp_file.name

                    result = extract_tables_from_pdf(temp_path)

                    if result["success"]:

                        st.success(result["message"])

                        for table in result["tables"]:

                            st.markdown(
                                f"**Page {table['page_number']}** "
                                f"· Table {table['table_number']}"
                            )

                            st.dataframe(
                                table["data"],
                                use_container_width=True
                            )

                    else:

                        st.warning(result["message"])

                except Exception as error:

                    st.error(f"Table extraction failed: {error}")

                finally:

                    if temp_path and os.path.exists(temp_path):
                        os.remove(temp_path)

    else:

        st.warning("Please upload and process a document first.")


# ==========================================================
# DOCUMENT SUMMARY PAGE
# ==========================================================

elif page == "Document Summary":

    page_header(
        "Document Summary",
        "Generate a concise and structured summary of your uploaded document."
    )

    document_text = st.session_state.document_text

    if document_text:

        if st.button(
            "Summarize Document",
            type="primary",
            use_container_width=True
        ):

            with st.spinner("Generating document summary..."):

                result = summarize_document(
                    document_text,
                    sentence_count=3
                )

            if result["success"]:

                st.success(result["message"])

                st.divider()

                st.subheader("Generated Summary")

                st.markdown(result["summary"])

            else:

                st.warning(result["message"])

    else:

        st.warning("Please upload and process a document first.")


# ==========================================================
# ASK QUESTIONS PAGE
# ==========================================================

elif page == "Ask Questions":

    page_header(
        "Ask Questions About Your Document",
        "Retrieve relevant information using suggested questions or your own queries."
    )

    document_text = st.session_state.document_text

    if document_text:

        document_result = extract_document_information(document_text)

        extracted_information = document_result.get(
            "extracted_information", {}
        )

        suggestions = generate_suggested_questions(
            extracted_information
        )

        if suggestions:

            st.subheader("Suggested Questions")

            st.caption(
                "Choose a question to view its extracted answer."
            )

            for index, item in enumerate(suggestions):

                if st.button(
                    item["question"],
                    key=f"suggested_question_{index}",
                    use_container_width=True
                ):

                    st.session_state.selected_question_answer = item["answer"]
                    st.session_state.selected_question_text = item["question"]

            if "selected_question_answer" in st.session_state:

                st.divider()

                st.success("Answer found in extracted information.")

                st.subheader(
                    st.session_state.selected_question_text
                )

                st.info(
                    str(st.session_state.selected_question_answer)
                )

        else:

            st.info(
                "No predefined questions are available for this document."
            )

        st.divider()

        st.subheader("Ask a Custom Question")

        question = st.text_input(
            "Enter your question",
            placeholder="Example: What is the invoice number?",
            key="custom_document_question"
        )

        if st.button(
            "Get Answer",
            type="primary",
            use_container_width=True
        ):

            if question.strip():

                result = answer_document_question(
                    document_text,
                    question
                )

                if result["success"]:

                    st.success(result["message"])

                    st.subheader("Answer")

                    st.info(result["answer"])

                else:

                    st.warning(result["message"])

            else:

                st.warning("Please enter a question.")

    else:

        st.warning("Please upload and process a document first.")


# ==========================================================
# DOWNLOADS PAGE
# ==========================================================

elif page == "Downloads":

    page_header(
        "Download Document Results",
        "Export extracted document information and content in convenient formats."
    )

    document_text = st.session_state.document_text

    if document_text:

        document_result = extract_document_information(document_text)

        export_data = {
            "document_name": st.session_state.document_name,
            "extraction_method": st.session_state.processing_method,
            "document_type": document_result.get("document_type"),
            "document_category": document_result.get("document_category"),
            "classification_evidence": document_result.get(
                "classification_evidence", []
            ),
            "extracted_information": document_result.get(
                "extracted_information", {}
            ),
            "extracted_text": document_text
        }

        json_data = json.dumps(
            export_data,
            indent=4,
            ensure_ascii=False
        )

        st.subheader("JSON Export")

        st.markdown(
            """
            <div class="content-card">
                <div class="card-heading">
                    Structured Document Results
                </div>
                <div class="card-description">
                    Export document classification, extracted fields,
                    processing details, and document text in JSON format.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.download_button(
            label="Download JSON",
            data=json_data,
            file_name="document_results.json",
            mime="application/json",
            use_container_width=True
        )

        st.divider()

        st.subheader("TXT Export")

        st.markdown(
            """
            <div class="content-card">
                <div class="card-heading">
                    Readable Document Report
                </div>
                <div class="card-description">
                    Export extracted information and document content
                    in a readable plain-text format.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        text_data = (
            f"Document: {st.session_state.document_name}\n"
            f"Extraction Method: {st.session_state.processing_method}\n"
            f"Document Type: {document_result.get('document_type')}\n"
            f"Document Category: {document_result.get('document_category')}\n\n"
            "Extracted Information:\n"
        )

        for field, value in document_result.get(
            "extracted_information", {}
        ).items():

            text_data += (
                f"{field.replace('_', ' ').title()}: {value}\n"
            )

        text_data += f"\nExtracted Text:\n{document_text}"

        st.download_button(
            label="Download TXT",
            data=text_data,
            file_name="document_results.txt",
            mime="text/plain",
            use_container_width=True
        )

    else:

        st.warning("Please upload and process a document first.")
