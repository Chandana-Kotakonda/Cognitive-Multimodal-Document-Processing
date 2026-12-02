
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

st.set_page_config(
    page_title="Cognitive Document Processing",
    page_icon="📄",
    layout="wide"
)


st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    .block-container {
        padding-top: 2rem;
    }

    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #172554;
    }

    .subtitle {
        font-size: 16px;
        color: #64748b;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)


# Application state
if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "document_name" not in st.session_state:
    st.session_state.document_name = ""

if "processing_method" not in st.session_state:
    st.session_state.processing_method = ""


# Sidebar navigation
st.sidebar.title("📄 Cognitive Document AI")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Upload & Process",
        "Extracted Information",
        "Table Extraction",
        "Document Summary",
        "Ask Questions",
        "Downloads"
    ]
)


# Home page
if page == "Home":

    st.markdown(
        '<div class="main-title">Cognitive Multimodal Document Processing System</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">An intelligent platform for extracting, analyzing, and understanding documents.</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Project Overview")

    st.write(
        """
        This application processes invoices, receipts, and business documents
        using document extraction, OCR, information extraction, and
        lightweight text analysis.
        """
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Core Modules", "8")

    with col2:
        st.metric("Supported Formats", "PDF, JPG, PNG")



    st.divider()

    st.subheader("Available Features")

    features = [
        "Document Upload and Validation",
        "PDF Text Extraction",
        "Image and Scanned PDF OCR",
        "Dynamic Document Information Extraction",
        "PDF Table Extraction",
        "Document Summarization",
        "Document-Based Question Answering",
        "JSON and TXT Downloads"
    ]

    for feature in features:
        st.write("✓", feature)


# Upload and process page
elif page == "Upload & Process":

    st.title("Upload & Process Documents")

    st.write(
        "Upload an invoice, receipt, or business document "
        "to extract its text."
    )

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["pdf", "jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        st.session_state.uploaded_file = uploaded_file
        st.write("**File name:**", uploaded_file.name)

        st.write(
            "**File size:**",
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

            if st.button("Process Document", type="primary"):

                with st.spinner("Processing your document..."):

                    document_text = ""
                    extraction_method = ""

                    if validation["file_type"] == ".pdf":

                        # Save uploaded PDF temporarily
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

    # Display extracted text
    if st.session_state.document_text:

        st.divider()

        st.subheader("Processing Results")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Document", st.session_state.document_name)

        with col2:
            st.metric("Extraction Method", st.session_state.processing_method)

        st.subheader("Extracted Text")

        st.text_area(
            "Document content",
            value=st.session_state.document_text,
            height=350
        )


# Placeholder pages

elif page == "Extracted Information":

    st.title("Extracted Document Information")

    document_text = st.session_state.document_text

    if document_text:

        document_result = extract_document_information(document_text)

        extracted_information = document_result.get(
            "extracted_information", {}
        )

        st.write(
            "Information automatically identified from your document."
        )

        st.write(
            f"**Document Type:** {document_result.get('document_type', 'Unknown')}"
        )

        st.write(
            f"**Document Category:** {document_result.get('document_category', 'Unknown')}"
        )

        st.divider()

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
            st.info("No structured information was identified in this document.")

    else:
        st.warning("Please upload and process a document first.")


elif page == "Table Extraction":

    st.title("PDF Table Extraction")

    if st.session_state.document_text:

        uploaded_file = st.session_state.get("uploaded_file")

        if uploaded_file is None:
            st.warning("Please upload a PDF document first.")

        elif not uploaded_file.name.lower().endswith(".pdf"):
            st.warning("Table extraction currently supports PDF documents only.")

        else:
            if st.button("Extract Tables", type="primary"):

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

                            st.write(
                                f"**Page:** {table['page_number']} | "
                                f"**Table:** {table['table_number']}"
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



elif page == "Document Summary":

    st.title("Document Summary")

    document_text = st.session_state.document_text

    if document_text:

        st.write(
            "Generate a concise summary of your uploaded document."
        )

        if st.button("Summarize Document", type="primary"):

            result = summarize_document(
                document_text,
                sentence_count=3
            )

            if result["success"]:

                st.success(result["message"])

                st.subheader("Generated Summary")

                st.write(result["summary"])

            else:

                st.warning(result["message"])

    else:

        st.warning("Please upload and process a document first.")


elif page == "Ask Questions":

    st.title("Ask Questions About Your Document")

    document_text = st.session_state.document_text

    if document_text:

        st.write(
            "Select a suggested question or enter your own question."
        )

        # Extract document-specific information
        document_result = extract_document_information(document_text)

        extracted_information = document_result.get(
            "extracted_information", {}
        )

        # Generate suggested questions
        suggestions = generate_suggested_questions(
            extracted_information
        )

        if suggestions:

            st.subheader("Suggested Questions")

            for index, item in enumerate(suggestions):

                if st.button(
                    item["question"],
                    key=f"suggested_question_{index}"
                ):

                    st.session_state.selected_question_answer = item["answer"]
                    st.session_state.selected_question_text = item["question"]

            if "selected_question_answer" in st.session_state:

                st.success("Answer found in extracted information.")

                st.subheader(
                    st.session_state.selected_question_text
                )

                st.info(str(st.session_state.selected_question_answer))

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

        if st.button("Get Answer", type="primary"):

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


elif page == "Downloads":

    st.title("Download Document Results")

    document_text = st.session_state.document_text

    if document_text:

        st.write(
            "Download the extracted text and structured information "
            "from your uploaded document."
        )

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

        st.subheader("Download JSON")

        st.download_button(
            label="Download JSON",
            data=json_data,
            file_name="document_results.json",
            mime="application/json"
        )

        st.divider()

        st.subheader("Download TXT")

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

            text_data += f"{field.replace('_', ' ').title()}: {value}\n"

        text_data += f"\nExtracted Text:\n{document_text}"

        st.download_button(
            label="Download TXT",
            data=text_data,
            file_name="document_results.txt",
            mime="text/plain"
        )

    else:
        st.warning("Please upload and process a document first.")
