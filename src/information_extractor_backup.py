
import re


# ============================================================
# 1. TEXT NORMALIZATION
# ============================================================

def normalize_text(text: str) -> str:
    """Normalize extracted document text without losing its structure."""

    if not text:
        return ""

    text = text.replace("\x00", " ")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# ============================================================
# 2. REUSABLE FIELD EXTRACTION
# ============================================================

def extract_field(text: str, patterns: list, field_type: str = "text"):
    """Extract a field using multiple regular expression patterns."""

    if not text:
        return None

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE | re.MULTILINE
        )

        if match:
            value = match.group(1).strip()
            value = value.strip(" :-|\t")

            if not value:
                continue

            if field_type == "amount":
                value = re.sub(
                    r"^(?:Rs\.?|INR|₹|USD|\$)\s*",
                    "",
                    value,
                    flags=re.IGNORECASE
                )
                value = value.replace(",", "")

            if value:
                return value

    return None


def extract_labeled_value(text: str, labels: list):
    """Extract a value appearing after a known field label."""

    if not text:
        return None

    for label in labels:
        pattern = (
            r"^\s*(?:"
            + label
            + r")\s*[:\-|]\s*(.+?)\s*$"
        )

        value = extract_field(text, [pattern])

        if value:
            return value

    return None


def extract_date_after_labels(text: str, labels: list):
    """Extract dates only when supported by nearby date labels."""

    if not text:
        return None

    for label in labels:
        pattern = (
            r"^\s*(?:"
            + label
            + r")\s*[:\-]?\s*"
            r"([A-Za-z0-9,./ -]{4,35})\s*$"
        )

        value = extract_field(text, [pattern])

        if value and re.search(r"\d{1,4}", value):
            return value

    return None


def extract_general_information(text: str) -> dict:
    """Extract common information useful across document types."""

    information = {}

    email = extract_field(
        text,
        [
            r"\b([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b"
        ]
    )

    phone = extract_field(
        text,
        [
            r"(?:Phone|Mobile|Contact)\s*(?:Number)?\s*"
            r"[:\-]?\s*(\+?\d[\d\s().-]{7,18}\d)"
        ]
    )

    if email:
        information["email"] = email

    if phone:
        information["phone"] = phone.strip()

    return information


# ============================================================
# 3. DOCUMENT CLASSIFICATION
# ============================================================

DOCUMENT_RULES = {

    "Invoice": {
        "category": "Financial and Transaction",
        "keywords": [
            "invoice number",
            "invoice no",
            "tax invoice",
            "bill to",
            "subtotal",
            "amount due",
            "invoice date"
        ]
    },

    "Receipt": {
        "category": "Financial and Transaction",
        "keywords": [
            "receipt number",
            "receipt no",
            "payment received",
            "transaction receipt",
            "payment method",
            "cashier"
        ]
    },

    "Restaurant Bill": {
        "category": "Financial and Transaction",
        "keywords": [
            "restaurant",
            "table number",
            "table no",
            "food items",
            "dining",
            "waiter",
            "service charge",
            "covers"
        ]
    },

    "Electricity Bill": {
        "category": "Financial and Transaction",
        "keywords": [
            "electricity bill",
            "consumer number",
            "meter number",
            "units consumed",
            "meter reading",
            "electricity charges",
            "kwh"
        ]
    },

    "Water Bill": {
        "category": "Financial and Transaction",
        "keywords": [
            "water bill",
            "water consumption",
            "water meter",
            "water connection number",
            "water charges"
        ]
    },

    "Gas Bill": {
        "category": "Financial and Transaction",
        "keywords": [
            "gas bill",
            "gas consumption",
            "gas connection",
            "gas charges"
        ]
    },

    "Internet / Mobile Bill": {
        "category": "Financial and Transaction",
        "keywords": [
            "broadband bill",
            "internet bill",
            "mobile bill",
            "telecom bill",
            "data usage",
            "mobile number",
            "plan charges"
        ]
    },

    "Payment Receipt": {
        "category": "Financial and Transaction",
        "keywords": [
            "payment confirmation",
            "transaction id",
            "transaction reference",
            "payment successful",
            "payment status"
        ]
    },

    "Certificate": {
        "category": "Education",
        "keywords": [
            "certificate of completion",
            "certificate of achievement",
            "certificate of participation",
            "this is to certify",
            "has successfully completed",
            "is hereby awarded",
            "credential id",
            "certificate of appreciation"
        ]
    },

    "Marksheet": {
        "category": "Education",
        "keywords": [
            "marksheet",
            "mark sheet",
            "statement of marks",
            "total marks",
            "percentage",
            "examination result",
            "grade point"
        ]
    },

    "Transcript": {
        "category": "Education",
        "keywords": [
            "academic transcript",
            "official transcript",
            "semester grades",
            "course credits",
            "grade point average"
        ]
    },

    "Degree Certificate": {
        "category": "Education",
        "keywords": [
            "degree certificate",
            "degree awarded",
            "bachelor of",
            "master of",
            "has been conferred"
        ]
    },

    "Resume": {
        "category": "Career",
        "keywords": [
            "resume",
            "curriculum vitae",
            "professional summary",
            "work experience",
            "technical skills",
            "career objective",
            "education qualification"
        ]
    },

    "Offer Letter": {
        "category": "Career",
        "keywords": [
            "offer letter",
            "letter of offer",
            "employment offer",
            "date of joining",
            "compensation package"
        ]
    },

    "Experience Letter": {
        "category": "Career",
        "keywords": [
            "experience certificate",
            "employment certificate",
            "worked with us",
            "relieving letter",
            "employment period"
        ]
    },

    "Internship Letter": {
        "category": "Career",
        "keywords": [
            "internship letter",
            "internship completion",
            "internship offer",
            "internship certificate",
            "internship duration",
            "intern position",
            "completed an internship",
            "internship at"
        ]
    },

    "Annual Report": {
        "category": "Reports",
        "keywords": [
            "annual report",
            "year ended",
            "annual financial performance",
            "shareholders"
        ]
    },

    "Financial Report": {
        "category": "Reports",
        "keywords": [
            "financial report",
            "profit and loss",
            "balance sheet",
            "financial performance",
            "revenue and expenses"
        ]
    },

    "Research Report": {
        "category": "Reports",
        "keywords": [
            "research report",
            "research methodology",
            "research findings",
            "literature review",
            "research objectives"
        ]
    },

    "Technical Report": {
        "category": "Reports",
        "keywords": [
            "technical report",
            "system architecture",
            "technical specifications",
            "implementation details"
        ]
    },

    "Project Report": {
        "category": "Reports",
        "keywords": [
            "project report",
            "project objectives",
            "project methodology",
            "project implementation"
        ]
    },

    "Bank Statement": {
        "category": "Banking",
        "keywords": [
            "bank statement",
            "account statement",
            "opening balance",
            "closing balance",
            "debit",
            "credit",
            "transaction date"
        ]
    },

    "Credit Card Statement": {
        "category": "Banking",
        "keywords": [
            "credit card statement",
            "minimum amount due",
            "total amount due",
            "credit card number"
        ]
    },

    "Loan Statement": {
        "category": "Banking",
        "keywords": [
            "loan statement",
            "loan account",
            "outstanding principal",
            "loan balance",
            "emi"
        ]
    },

    "Rental Agreement": {
        "category": "Legal and Administrative",
        "keywords": [
            "rental agreement",
            "landlord",
            "tenant",
            "security deposit",
            "monthly rent"
        ]
    },

    "Contract": {
        "category": "Legal and Administrative",
        "keywords": [
            "agreement between",
            "terms and conditions",
            "contract agreement",
            "parties to this agreement",
            "effective date"
        ]
    },

    "Official Letter": {
        "category": "Legal and Administrative",
        "keywords": [
            "official letter",
            "dear sir",
            "dear madam",
            "subject:",
            "regards"
        ]
    },

    "Notice": {
        "category": "Legal and Administrative",
        "keywords": [
            "notice",
            "hereby notified",
            "notice period",
            "response deadline"
        ]
    },

    "Lab Report": {
        "category": "Healthcare",
        "keywords": [
            "laboratory report",
            "test result",
            "reference range",
            "specimen",
            "blood test"
        ]
    },

    "Prescription": {
        "category": "Healthcare",
        "keywords": [
            "prescription",
            "prescribed medication",
            "dosage",
            "medicine",
            "rx"
        ]
    },

    "Hospital Bill": {
        "category": "Healthcare",
        "keywords": [
            "hospital bill",
            "hospital charges",
            "patient bill",
            "room charges"
        ]
    },

    "Discharge Summary": {
        "category": "Healthcare",
        "keywords": [
            "discharge summary",
            "date of admission",
            "date of discharge",
            "discharge diagnosis"
        ]
    },

    "General Document": {
        "category": "General",
        "keywords": []
    }
}


def detect_document_type(text: str) -> dict:
    """
    Detect the most likely document type using keyword evidence.
    This is a rule-based classifier, not an ML model.
    """

    normalized = normalize_text(text).lower()

    if not normalized:
        return {
            "document_type": "General Document",
            "document_category": "General",
            "classification_evidence": []
        }

    scores = {}

    for document_type, rules in DOCUMENT_RULES.items():

        if document_type == "General Document":
            continue

        matched = [
            keyword
            for keyword in rules["keywords"]
            if keyword in normalized
        ]

        if matched:
            scores[document_type] = {
                "score": len(matched),
                "evidence": matched
            }

    # Give stronger weight to distinctive document indicators.
    specificity_bonus = {
        "Invoice": [
            "invoice number",
            "tax invoice"
        ],

        "Restaurant Bill": [
            "table number",
            "food items"
        ],

        "Electricity Bill": [
            "consumer number",
            "meter number"
        ],

        "Certificate": [
            "certificate of completion",
            "certificate of achievement"
        ],

        "Degree Certificate": [
            "degree certificate",
            "degree awarded",
            "has been conferred"
        ],

        "Transcript": [
            "academic transcript",
            "official transcript"
        ],

        "Experience Letter": [
            "experience letter",
            "experience certificate"
        ],

        "Internship Letter": [
            "internship letter",
            "internship completion",
            "internship certificate"
        ],

        "Resume": [
            "resume",
            "curriculum vitae",
            "professional summary"
        ],

        "Research Report": [
            "research report"
        ],

        "Credit Card Statement": [
            "credit card statement"
        ],

        "Discharge Summary": [
            "discharge summary"
        ]
    }

    for document_type, indicators in specificity_bonus.items():

        if document_type in scores:
            for indicator in indicators:
                if indicator in normalized:
                    scores[document_type]["score"] += 3

    if not scores:
        return {
            "document_type": "General Document",
            "document_category": "General",
            "classification_evidence": []
        }

    best_type = max(
        scores,
        key=lambda item: scores[item]["score"]
    )

    best_score = scores[best_type]["score"]

    if best_score < 2:
        return {
            "document_type": "General Document",
            "document_category": "General",
            "classification_evidence": []
        }

    return {
        "document_type": best_type,
        "document_category": DOCUMENT_RULES[best_type]["category"],
        "classification_evidence": scores[best_type]["evidence"]
    }


# ============================================================
# 4. CERTIFICATE INFORMATION EXTRACTION
# ============================================================

def extract_certificate_information(text: str) -> dict:
    """
    Extract common certificate information across different layouts.
    Fields are included only when supported by the text.
    """

    information = {}

    recipient = extract_field(
        text,
        [
            r"(?:this is to certify that|this certificate is awarded to|"
            r"certificate is presented to|presented to|awarded to|"
            r"certifies that|recipient name)\s*[:\-]?\s*"
            r"([A-Z][A-Za-z .'-]{1,70}?)(?=\s+(?:has successfully|"
            r"for successfully|for completing|has completed|"
            r"who has|on completion)|[,.\n]|$)"
        ]
    )

    issuer = extract_labeled_value(
        text,
        [
            r"Issuing Organization",
            r"Issued By",
            r"Presented By",
            r"Organization",
            r"Institution",
            r"Training Provider"
        ]
    )

    certification = extract_field(
        text,
        [
            r"(?:Certificate Title|Certification Name|Course Name|"
            r"Program Name|Course Title|Name of Course)\s*[:\-]\s*(.+)",

            r"\bfor\s+(?:the\s+)?"
            r"(Bachelor of [A-Za-z0-9 &(),-]+|"
            r"Master of [A-Za-z0-9 &(),-]+|"
            r"Doctor of [A-Za-z0-9 &(),-]+)"
            r"(?=[.\n]|$)",

            r"successfully completed\s+(?:the\s+)?"
            r"(.+?)(?=\s+(?:course|program|training)\b|[.,\n]|$)",

            r"completion of\s+(?:the\s+)?(.+?)(?=[.,\n]|$)"
        ]
    )

    certificate_id = extract_labeled_value(
        text,
        [
            r"Certificate ID",
            r"Certificate Number",
            r"Certificate No",
            r"Credential ID",
            r"Credential Number",
            r"Verification ID",
            r"Certificate Code"
        ]
    )

    issue_date = extract_date_after_labels(
        text,
        [
            r"Issue Date",
            r"Date of Issue",
            r"Issued On",
            r"Awarded On",
            r"Date Awarded",
            r"Date of Award",
            r"Award Date"
        ]
    )

    completion_date = extract_date_after_labels(
        text,
        [
            r"Completion Date",
            r"Completed On",
            r"Date of Completion"
        ]
    )

    expiry_date = extract_date_after_labels(
        text,
        [
            r"Expiry Date",
            r"Expiration Date",
            r"Valid Until",
            r"Valid Through"
        ]
    )

    signatory = extract_labeled_value(
        text,
        [
            r"Authorized By",
            r"Signed By",
            r"Signature",
            r"Director",
            r"Instructor"
        ]
    )

    field_values = {
        "recipient_name": recipient,
        "issuing_organization": issuer,
        "certification_name": certification,
        "certificate_id": certificate_id,
        "issue_date": issue_date,
        "completion_date": completion_date,
        "expiry_date": expiry_date,
        "signatory": signatory
    }

    for key, value in field_values.items():
        if value:
            information[key] = value

    information.update(extract_general_information(text))

    return information


# ============================================================
# 5. INVOICE EXTRACTION
# ============================================================

def extract_invoice_information(text: str) -> dict:
    """Maintain invoice extraction functionality."""

    if not text or not text.strip():
        return {
            "invoice_number": None,
            "invoice_date": None,
            "vendor_name": None,
            "customer_name": None,
            "subtotal": None,
            "tax": None,
            "total_amount": None
        }

    amount_pattern = (
        r"[:\-]?\s*(?:Rs\.?|INR|₹)?\s*"
        r"([\d,]+(?:\.\d{1,2})?)"
    )

    return {
        "invoice_number": extract_field(
            text,
            [
                r"^\s*Invoice\s*(?:Number|No\.?|#)\s*[:\-]?\s*(.+?)\s*$"
            ]
        ),

        "invoice_date": extract_date_after_labels(
            text,
            [
                r"Invoice Date",
                r"Date"
            ]
        ),

        "vendor_name": extract_labeled_value(
            text,
            [
                r"Vendor Name",
                r"Vendor",
                r"Seller",
                r"Supplier"
            ]
        ),

        "customer_name": extract_labeled_value(
            text,
            [
                r"Customer Name",
                r"Customer",
                r"Buyer",
                r"Bill To"
            ]
        ),

        "subtotal": extract_field(
            text,
            [
                r"^\s*Subtotal" + amount_pattern
            ],
            "amount"
        ),

        "tax": extract_field(
            text,
            [
                r"^\s*(?:Tax|GST|Total Tax)" + amount_pattern
            ],
            "amount"
        ),

        "total_amount": extract_field(
            text,
            [
                r"^\s*(?:Grand Total|Total Amount|Amount Due|Total)"
                + amount_pattern
            ],
            "amount"
        )
    }


# ============================================================
# 6. GENERAL KEY-VALUE EXTRACTION
# ============================================================

def extract_general_key_value_pairs(text: str) -> dict:
    """Identify additional explicitly labelled fields."""

    information = {}

    field_mapping = {
        "name": "candidate_name",
        "full_name": "candidate_name",
        "report_title": "report_title",
        "project_title": "report_title",
        "title": "report_title",
        "gst": "tax",
        "grand_total": "total_amount",
        "total": "total_amount",
        "amount_due": "total_amount",
        "invoice_no": "invoice_number",
        "date": "invoice_date",
        "cardholder": "account_holder",
        "restaurant_name": "merchant_name",
        "certificate_number": "certificate_id"
    }

    for line in text.splitlines():

        match = re.match(
            r"^\s*([A-Za-z][A-Za-z /()_-]{1,35})\s*:\s*(.{2,150})$",
            line
        )

        if match:
            key = match.group(1).strip().lower()
            value = match.group(2).strip()

            key = re.sub(
                r"[^a-z0-9]+",
                "_",
                key
            ).strip("_")

            standardized_key = field_mapping.get(key, key)

            if standardized_key and value:
                information[standardized_key] = value

    return information


# ============================================================
# 7. DOCUMENT-SPECIFIC INFORMATION EXTRACTION
# ============================================================

def extract_document_specific_information(
    text: str,
    document_type: str
) -> dict:
    """Extract information based on the detected document type."""

    information = {}

    # --------------------------------------------------------
    # FINANCIAL AND TRANSACTION DOCUMENTS
    # --------------------------------------------------------

    if document_type in [
        "Invoice",
        "Receipt",
        "Restaurant Bill",
        "Payment Receipt"
    ]:

        information.update(
            extract_invoice_information(text)
        )

        extra_fields = {
            "transaction_id": [
                r"Transaction ID",
                r"Transaction Reference",
                r"Reference Number"
            ],
            "payment_method": [
                r"Payment Method",
                r"Mode of Payment",
                r"Paid Through"
            ],
            "payment_status": [
                r"Payment Status",
                r"Status"
            ],
            "merchant_name": [
                r"Merchant",
                r"Restaurant Name",
                r"Store Name"
            ],
            "table_number": [
                r"Table Number",
                r"Table No"
            ],
            "due_date": [
                r"Due Date",
                r"Payment Due Date"
            ]
        }

        for key, labels in extra_fields.items():
            value = extract_labeled_value(text, labels)

            if value:
                information[key] = value

    # --------------------------------------------------------
    # UTILITY BILLS
    # --------------------------------------------------------

    elif document_type in [
        "Electricity Bill",
        "Water Bill",
        "Gas Bill",
        "Internet / Mobile Bill"
    ]:

        fields = {
            "provider_name": [
                r"Provider Name",
                r"Service Provider",
                r"Electricity Board",
                r"Utility Provider"
            ],
            "customer_name": [
                r"Customer Name",
                r"Consumer Name",
                r"Account Holder"
            ],
            "consumer_number": [
                r"Consumer Number",
                r"Consumer No",
                r"Account Number",
                r"Service Number"
            ],
            "meter_number": [
                r"Meter Number",
                r"Meter No"
            ],
            "billing_period": [
                r"Billing Period",
                r"Bill Period"
            ],
            "units_consumed": [
                r"Units Consumed",
                r"Consumption Units",
                r"Energy Consumed"
            ],
            "total_amount": [
                r"Total Amount",
                r"Amount Due",
                r"Total Bill"
            ],
            "due_date": [
                r"Due Date",
                r"Last Date for Payment"
            ]
        }

        for key, labels in fields.items():
            value = extract_labeled_value(text, labels)

            if value:
                information[key] = value

    # --------------------------------------------------------
    # EDUCATION DOCUMENTS
    # --------------------------------------------------------

    elif document_type in [
        "Certificate",
        "Marksheet",
        "Transcript",
        "Degree Certificate"
    ]:

        information.update(
            extract_certificate_information(text)
        )

        if document_type != "Certificate":

            fields = {
                "student_name": [
                    r"Student Name",
                    r"Candidate Name",
                    r"Name of Student"
                ],

                "institution_name": [
                    r"Institution Name",
                    r"College Name",
                    r"University Name",
                    r"School Name"
                ],

                "qualification": [
                    r"Qualification",
                    r"Degree"
                ],

                "course": [
                    r"Course",
                    r"Program",
                    r"Programme",
                    r"Course Name"
                ],

                "semester": [
                    r"Semester",
                    r"Semester Number",
                    r"Sem"
                ],

                "total_marks": [
                    r"Total Marks",
                    r"Marks Obtained"
                ],

                "percentage": [
                    r"Percentage"
                ],

                "cgpa": [
                    r"CGPA",
                    r"Cumulative GPA",
                    r"Cumulative Grade Point Average"
                ],

                "grade": [
                    r"Grade",
                    r"Class Obtained"
                ]
            }

            for key, labels in fields.items():
                value = extract_labeled_value(text, labels)

                if value:
                    information[key] = value

    # --------------------------------------------------------
    # CAREER DOCUMENTS
    # --------------------------------------------------------

    elif document_type in [
        "Offer Letter",
        "Experience Letter",
        "Internship Letter"
    ]:

        name_patterns = [
            r"Dear\s+([A-Z][A-Za-z.'-]*(?:\s+[A-Z][A-Za-z.'-]*){1,3})(?=[,\n])",

            r"This is to certify that\s+"
            r"([A-Z][A-Za-z.'-]*(?:\s+[A-Z][A-Za-z.'-]*){1,3})"
            r"(?=[,\n])"
        ]

        candidate_name = extract_field(
            text,
            name_patterns
        )

        if candidate_name:
            information["candidate_name"] = candidate_name

        if document_type == "Offer Letter":

            fields = {
                "job_position": [
                    r"position\s+of\s+"
                    r"([A-Za-z][A-Za-z0-9 &()/,-]*?)"
                    r"(?=\s+at\b)"
                ],

                "company_name": [
                    r"position\s+of\s+"
                    r"[A-Za-z][A-Za-z0-9 &()/,-]*?"
                    r"\s+at\s+"
                    r"([A-Z][A-Za-z0-9&.,'() -]+?)(?=[.\n])"
                ],

                "date_of_joining": [
                    r"Date of Joining\s*[:\-]\s*(.+)",
                    r"Joining Date\s*[:\-]\s*(.+)"
                ],

                "annual_salary": [
                    r"Annual Salary\s*[:\-]\s*(.+)",
                    r"Annual Compensation\s*[:\-]\s*(.+)",
                    r"CTC\s*[:\-]\s*(.+)"
                ],

                "location": [
                    r"Location\s*[:\-]\s*(.+)",
                    r"Work Location\s*[:\-]\s*(.+)"
                ]
            }

        elif document_type == "Experience Letter":

            fields = {
                "company_name": [
                    r"worked\s+at\s+"
                    r"([A-Z][A-Za-z0-9&.,'() -]+?)(?=\s+as\b)"
                ],

                "designation": [
                    r"worked\s+at\s+"
                    r"[A-Z][A-Za-z0-9&.,'() -]+?"
                    r"\s+as\s+(?:a|an)\s+"
                    r"([A-Za-z][A-Za-z0-9 &()/,-]*?)(?=[.\n])"
                ],

                "employment_period": [
                    r"Employment Period\s*[:\-]\s*(.+)",
                    r"Duration of Employment\s*[:\-]\s*(.+)",
                    r"Period of Employment\s*[:\-]\s*(.+)"
                ],

                "date_of_issue": [
                    r"Date of Issue\s*[:\-]\s*(.+)",
                    r"Issue Date\s*[:\-]\s*(.+)"
                ]
            }

        else:  # Internship Letter

            fields = {
                "organization": [
                    r"internship\s+at\s+"
                    r"([A-Z][A-Za-z0-9&.,'() -]+?)(?=[.\n])"
                ],

                "internship_role": [
                    r"Internship Role\s*[:\-]\s*(.+)",
                    r"Intern Position\s*[:\-]\s*(.+)",
                    r"Role\s*[:\-]\s*(.+)"
                ],

                "internship_duration": [
                    r"Internship Duration\s*[:\-]\s*(.+)",
                    r"Duration\s*[:\-]\s*(.+)"
                ],

                "start_date": [
                    r"Start Date\s*[:\-]\s*(.+)",
                    r"Internship Start Date\s*[:\-]\s*(.+)"
                ],

                "end_date": [
                    r"End Date\s*[:\-]\s*(.+)",
                    r"Internship End Date\s*[:\-]\s*(.+)"
                ]
            }

        for key, patterns in fields.items():
            value = extract_field(text, patterns)

            if value:
                information[key] = value

    # --------------------------------------------------------
    # RESUME
    # --------------------------------------------------------

    elif document_type == "Resume":

        fields = {
            "candidate_name": [
                r"Candidate Name",
                r"Full Name",
                r"Name"
            ],
            "location": [
                r"Location",
                r"Address",
                r"City"
            ],
            "skills": [
                r"Technical Skills",
                r"Skills",
                r"Core Competencies"
            ],
            "education": [
                r"Education",
                r"Educational Qualification"
            ],
            "experience": [
                r"Work Experience",
                r"Experience"
            ]
        }

        for key, labels in fields.items():
            value = extract_labeled_value(text, labels)

            if value:
                information[key] = value

        information.update(
            extract_general_information(text)
        )

    # --------------------------------------------------------
    # REPORT DOCUMENTS
    # --------------------------------------------------------

    elif document_type in [
        "Annual Report",
        "Financial Report",
        "Research Report",
        "Technical Report",
        "Project Report"
    ]:

        fields = {
            "report_title": [
                r"Report Title",
                r"Title",
                r"Project Title"
            ],
            "author": [
                r"Author",
                r"Prepared By",
                r"Submitted By"
            ],
            "organization": [
                r"Organization",
                r"Company",
                r"Institution"
            ],
            "reporting_period": [
                r"Reporting Period",
                r"Financial Year",
                r"Report Period"
            ]
        }

        for key, labels in fields.items():
            value = extract_labeled_value(text, labels)

            if value:
                information[key] = value

    # --------------------------------------------------------
    # BANKING DOCUMENTS
    # --------------------------------------------------------

    elif document_type in [
        "Bank Statement",
        "Credit Card Statement",
        "Loan Statement"
    ]:

        fields = {
            "bank_name": [
                r"Bank Name",
                r"Bank"
            ],
            "account_holder": [
                r"Account Holder",
                r"Account Name",
                r"Cardholder"
            ],
            "statement_period": [
                r"Statement Period",
                r"Statement Date"
            ],
            "opening_balance": [
                r"Opening Balance"
            ],
            "closing_balance": [
                r"Closing Balance"
            ],
            "total_amount_due": [
                r"Total Amount Due",
                r"Outstanding Balance"
            ]
        }

        for key, labels in fields.items():
            value = extract_labeled_value(text, labels)

            if value:
                information[key] = value

    # --------------------------------------------------------
    # LEGAL AND ADMINISTRATIVE DOCUMENTS
    # --------------------------------------------------------

    elif document_type in [
        "Rental Agreement",
        "Contract",
        "Official Letter",
        "Notice"
    ]:

        fields = {
            "sender": [
                r"Sender",
                r"From"
            ],
            "recipient": [
                r"Recipient",
                r"To"
            ],
            "subject": [
                r"Subject"
            ],
            "agreement_date": [
                r"Agreement Date",
                r"Effective Date"
            ],
            "expiry_date": [
                r"Expiry Date",
                r"End Date"
            ],
            "reference_number": [
                r"Reference Number",
                r"Reference No",
                r"Document Number"
            ]
        }

        for key, labels in fields.items():
            value = extract_labeled_value(text, labels)

            if value:
                information[key] = value

    # --------------------------------------------------------
    # HEALTHCARE DOCUMENTS
    # --------------------------------------------------------

    elif document_type in [
        "Lab Report",
        "Prescription",
        "Hospital Bill",
        "Discharge Summary"
    ]:

        fields = {
            "patient_name": [
                r"Patient Name",
                r"Name of Patient"
            ],
            "hospital_name": [
                r"Hospital Name",
                r"Healthcare Provider"
            ],
            "doctor_name": [
                r"Doctor Name",
                r"Consultant Name"
            ],
            "report_date": [
                r"Report Date",
                r"Date of Report"
            ],
            "admission_date": [
                r"Admission Date",
                r"Date of Admission"
            ],
            "discharge_date": [
                r"Discharge Date",
                r"Date of Discharge"
            ]
        }

        for key, labels in fields.items():
            value = extract_labeled_value(text, labels)

            if value:
                information[key] = value

    # --------------------------------------------------------
    # GENERAL DOCUMENTS
    # --------------------------------------------------------

    if document_type == "General Document":
        information.update(
            extract_general_information(text)
        )

        information.update(
            extract_general_key_value_pairs(text)
        )

    return information


# ============================================================
# 8. MAIN DOCUMENT INFORMATION EXTRACTION
# ============================================================

def extract_document_information(text: str) -> dict:
    """
    Main function:
    1. Classifies the document.
    2. Extracts document-specific information.
    3. Returns a consistent structured result.
    """

    if not text or not text.strip():
        return {
            "document_type": "General Document",
            "document_category": "General",
            "classification_evidence": [],
            "extracted_information": {}
        }

    classification = detect_document_type(text)

    # The classifier returns a dictionary.
    document_type = classification.get(
        "document_type",
        "General Document"
    )

    category = classification.get(
        "document_category",
        "General"
    )

    evidence = classification.get(
        "classification_evidence",
        []
    )

    information = extract_document_specific_information(
        text,
        document_type
    )

    return {
        "document_type": document_type,
        "document_category": category,
        "classification_evidence": evidence,
        "extracted_information": information
    }
