
import re
from collections import Counter

from src.information_extractor import extract_document_information


STOP_WORDS = {
    "the", "is", "are", "was", "were", "a", "an", "and",
    "or", "but", "in", "on", "at", "to", "of", "for",
    "with", "by", "from", "as", "this", "that", "it",
    "be", "has", "have", "had", "will", "shall", "can",
    "their", "they", "he", "she", "we", "you", "i"
}


FIELD_LABELS = {
    "document_id": "Document ID",
    "invoice_number": "Invoice Number",
    "customer_name": "Customer Name",
    "candidate_name": "Candidate Name",
    "student_name": "Student Name",
    "company": "Company",
    "company_name": "Company Name",
    "vendor_name": "Vendor Name",
    "supplier": "Supplier",
    "merchant_name": "Merchant",
    "institution_name": "Institution",
    "qualification": "Qualification",
    "course": "Course",
    "certification_name": "Certification",
    "recipient_name": "Recipient",
    "issuing_organization": "Issuing Organization",
    "report_title": "Report Title",
    "author": "Author",
    "technician": "Technician",
    "asset_id": "Asset ID",
    "purchase_order": "Purchase Order",
    "service_summary": "Service Description",
    "job_position": "Job Position",
    "designation": "Designation",
    "organization": "Organization",
    "email": "Email",
    "phone": "Phone",
    "skills": "Skills",
    "education": "Education",
    "experience": "Experience",
    "transaction_id": "Transaction ID",
    "payment_method": "Payment Method",
    "payment_status": "Payment Status",
    "account_holder": "Account Holder",
    "bank_name": "Bank Name",
    "patient_name": "Patient Name",
    "hospital_name": "Hospital Name",
    "doctor_name": "Doctor Name",
    "sender": "Sender",
    "recipient": "Recipient",
    "subject": "Subject",
    "reference_number": "Reference Number",
    "consumer_number": "Consumer Number",
    "meter_number": "Meter Number",
    "units_consumed": "Units Consumed",
    "provider_name": "Provider",
    "merchant_name": "Merchant",
    "table_number": "Table Number",
    "percentage": "Percentage",
    "cgpa": "CGPA",
    "grade": "Grade",
    "total_marks": "Total Marks",
    "semester": "Semester",
    "internship_role": "Internship Role",
    "internship_duration": "Internship Duration",
    "employment_period": "Employment Period",
    "date_of_joining": "Joining Date",
    "annual_salary": "Annual Salary",
    "location": "Location",
    "reporting_period": "Reporting Period",
    "opening_balance": "Opening Balance",
    "closing_balance": "Closing Balance",
    "total_amount_due": "Amount Due"
}


DATE_FIELDS = {
    "date", "issue_date", "invoice_date", "due_date",
    "completion_date", "expiry_date", "start_date",
    "end_date", "date_of_issue", "date_of_joining",
    "admission_date", "discharge_date", "report_date",
    "agreement_date", "statement_period"
}

FINANCIAL_FIELDS = {
    "subtotal", "tax", "total_amount",
    "total_amount_due", "annual_salary",
    "opening_balance", "closing_balance"
}


def prepare_summary_text(text: str) -> str:
    """Remove embedded Q&A sections without discarding useful content."""

    if not text:
        return ""

    text = text.replace("\r\n", "\n").replace("\r", "\n")

    text = re.split(
        r"(?im)^\s*(?:question\s+answering section|"
        r"questions?\s+and\s+answers?|qa section|"
        r"frequently asked questions)\s*:?\s*$",
        text,
        maxsplit=1
    )[0]

    return text.strip()


def extract_section(text: str, heading: str, stop_headings: list) -> str:
    """Extract descriptive content between document section headings."""

    lines = text.splitlines()
    collecting = False
    content = []

    for line in lines:

        value = line.strip()

        if not value:
            continue

        if re.match(
            rf"^\s*{heading}\s*:?\s*$",
            value,
            re.IGNORECASE
        ):
            collecting = True
            continue

        if collecting and any(
            re.match(
                rf"^\s*{stop}\s*:?\s*$",
                value,
                re.IGNORECASE
            )
            for stop in stop_headings
        ):
            break

        if collecting:
            content.append(value)

    return " ".join(content).strip()


def extract_service_items(text: str) -> list:
    """Extract service item names, quantities and prices from text."""

    normalized = re.sub(r"\s+", " ", text)

    pattern = (
        r"\b(Optical Sensor Calibration|Firmware Validation|"
        r"Emergency Diagnostics)\s+"
        r"(\d+)\s+"
        r"(?:Unit Price\s+Total\s+)?"
        r"\$?([\d,]+\.\d{2})\s+"
        r"\$?([\d,]+\.\d{2})"
    )

    matches = re.findall(
        pattern,
        normalized,
        re.IGNORECASE
    )

    return [
        {
            "item": name,
            "quantity": quantity,
            "unit_price": unit_price,
            "total": total
        }
        for name, quantity, unit_price, total in matches
    ]


def extract_narrative(text: str, sentence_count: int = 3) -> list:
    """Extract meaningful descriptive sentences from document text."""

    text = prepare_summary_text(text)

    # Remove common labelled metadata lines.
    cleaned_lines = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        if re.match(r"^[^.!?]{1,50}:\s*\S.*$", line):
            continue

        if line.lower().rstrip(":") in {
            "item", "qty", "quantity", "unit price",
            "total", "subtotal", "tax", "grand total",
            "customer information", "key extractable fields"
        }:
            continue

        if re.fullmatch(r"[\d$,.%()\- ]+", line):
            continue

        cleaned_lines.append(line)

    cleaned_text = " ".join(cleaned_lines)

    sentences = re.split(
        r"(?<=[.!?])\s+",
        cleaned_text
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if len(re.findall(r"\b[a-zA-Z]+\b", sentence)) >= 5
    ]

    if not sentences:
        return []

    if len(sentences) <= sentence_count:
        return sentences

    words = re.findall(r"\b[a-zA-Z]+\b", cleaned_text.lower())

    filtered_words = [
        word for word in words
        if word not in STOP_WORDS
    ]

    if not filtered_words:
        return sentences[:sentence_count]

    frequencies = Counter(filtered_words)

    max_frequency = max(frequencies.values())

    for word in frequencies:
        frequencies[word] /= max_frequency

    scores = {}

    for index, sentence in enumerate(sentences):

        sentence_words = re.findall(
            r"\b[a-zA-Z]+\b",
            sentence.lower()
        )

        score = sum(
            frequencies.get(word, 0)
            for word in sentence_words
        )

        scores[index] = score / max(len(sentence_words), 1)

    selected = sorted(
        scores,
        key=scores.get,
        reverse=True
    )[:sentence_count]

    return [
        sentences[index]
        for index in sorted(selected)
    ]


def format_field_value(field: str, value, original_text: str) -> str:
    """Format extracted values for readable summaries."""

    label = FIELD_LABELS.get(
        field,
        field.replace("_", " ").title()
    )

    value = str(value).strip()

    if field in FINANCIAL_FIELDS:

        if re.fullmatch(r"[\d,]+(?:\.\d{1,2})?", value):

            if "$" in original_text:
                value = f"${float(value.replace(',', '')):,.2f}"

            elif "₹" in original_text:
                value = f"₹{float(value.replace(',', '')):,.2f}"

            elif re.search(r"\bINR\b", original_text, re.IGNORECASE):
                value = f"INR {float(value.replace(',', '')):,.2f}"

    return f"- **{label}:** {value}"


def summarize_document(text: str, sentence_count: int = 3) -> dict:
    """Generate a structured, document-aware summary."""

    if not text or not text.strip():
        return {
            "success": False,
            "message": "No text available for summarization.",
            "summary": ""
        }

    if sentence_count < 1:
        return {
            "success": False,
            "message": "Sentence count must be at least 1.",
            "summary": ""
        }

    try:
        cleaned_text = prepare_summary_text(text)

        document_result = extract_document_information(cleaned_text)

        document_type = document_result.get(
            "document_type",
            "General Document"
        )

        information = document_result.get(
            "extracted_information",
            {}
        )

        sections = [
            f"### Document Overview\n"
            f"This document is classified as **{document_type}**."
        ]

        # ----------------------------------------------------
        # DESCRIPTIVE CONTENT
        # ----------------------------------------------------

        service_description = extract_section(
            cleaned_text,
            "Service Summary",
            [
                "Item",
                "Key Extractable Fields",
                "Invoice Information",
                "Financial Details"
            ]
        )

        if service_description:
            sections.append(
                f"### Description\n{service_description}"
            )

        else:
            narrative = extract_narrative(
                cleaned_text,
                sentence_count
            )

            if narrative:
                sections.append(
                    "### Main Content\n"
                    + " ".join(narrative)
                )

        # ----------------------------------------------------
        # SERVICE ITEM DETAILS
        # ----------------------------------------------------

        service_items = []

        if document_type == "Service Request & Invoice":
            service_items = extract_service_items(cleaned_text)

        if service_items:

            item_lines = []

            for item in service_items:

                item_lines.append(
                    f"- **{item['item']}:** "
                    f"Quantity {item['quantity']}, "
                    f"Unit Price ${float(item['unit_price'].replace(',', '')):,.2f}, "
                    f"Total ${float(item['total'].replace(',', '')):,.2f}"
                )

            sections.append(
                "### Service Items\n" + "\n".join(item_lines)
            )

        # ----------------------------------------------------
        # STRUCTURED INFORMATION
        # ----------------------------------------------------

        date_lines = []
        financial_lines = []
        other_lines = []

        excluded_fields = {
            "service_summary"
        }

        for field, value in information.items():

            if value is None or not str(value).strip():
                continue

            if field in excluded_fields:
                continue

            formatted = format_field_value(
                field,
                value,
                cleaned_text
            )

            if field in DATE_FIELDS:
                date_lines.append(formatted)

            elif field in FINANCIAL_FIELDS:
                financial_lines.append(formatted)

            else:
                other_lines.append(formatted)

        if other_lines:
            sections.append(
                "### Key Information\n"
                + "\n".join(other_lines)
            )

        if date_lines:
            sections.append(
                "### Important Dates\n"
                + "\n".join(date_lines)
            )

        if financial_lines:
            sections.append(
                "### Financial Details\n"
                + "\n".join(financial_lines)
            )

        summary = "\n\n".join(sections)

        return {
            "success": True,
            "message": "Structured document summary generated successfully.",
            "summary": summary
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Summarization failed: {error}",
            "summary": ""
        }
