
from src.information_extractor import extract_document_information


TEST_CASES = [
    {
        "name": "Receipt",
        "text": """
        PAYMENT RECEIPT
        Receipt Number: REC-101
        Payment Received: 1500
        Payment Method: UPI
        Transaction ID: TXN-101
        """,
        "expected_type": "Receipt",
        "expected_category": "Financial and Transaction",
        "expected_fields": {
            "transaction_id": "TXN-101",
            "payment_method": "UPI"
        }
    },
    {
        "name": "Electricity Bill",
        "text": """
        ELECTRICITY BILL
        Consumer Number: EB-1001
        Meter Number: MTR-200
        Units Consumed: 250
        Total Amount: 1800
        Due Date: 15-12-2026
        """,
        "expected_type": "Electricity Bill",
        "expected_category": "Financial and Transaction",
        "expected_fields": {
            "consumer_number": "EB-1001",
            "meter_number": "MTR-200",
            "units_consumed": "250"
        }
    },
    {
        "name": "Water Bill",
        "text": """
        WATER BILL
        Water Consumption: 20 units
        Water Meter: WM-100
        Water Charges: 500
        """,
        "expected_type": "Water Bill",
        "expected_category": "Financial and Transaction",
        "expected_fields": {}
    },
    {
        "name": "Gas Bill",
        "text": """
        GAS BILL
        Gas Connection: GAS-101
        Gas Consumption: 15 units
        Gas Charges: 900
        """,
        "expected_type": "Gas Bill",
        "expected_category": "Financial and Transaction",
        "expected_fields": {}
    },
    {
        "name": "Mobile Bill",
        "text": """
        MOBILE BILL
        Mobile Number: 9876543210
        Data Usage: 20 GB
        Plan Charges: 499
        """,
        "expected_type": "Internet / Mobile Bill",
        "expected_category": "Financial and Transaction",
        "expected_fields": {}
    },
    {
        "name": "Research Report",
        "text": """
        RESEARCH REPORT
        Research Objectives: Study customer behaviour
        Research Methodology: Survey
        Research Findings: Customer satisfaction improved
        Report Title: Customer Behaviour Study
        Author: Priya Sharma
        """,
        "expected_type": "Research Report",
        "expected_category": "Reports",
        "expected_fields": {
            "report_title": "Customer Behaviour Study",
            "author": "Priya Sharma"
        }
    },
    {
        "name": "Project Report",
        "text": """
        PROJECT REPORT
        Project Objectives: Build a document processor
        Project Methodology: Python implementation
        Project Implementation: Completed
        Project Title: Document Processing System
        """,
        "expected_type": "Project Report",
        "expected_category": "Reports",
        "expected_fields": {}
    },
    {
        "name": "Annual Report",
        "text": """
        ANNUAL REPORT
        Annual Financial Performance: Positive
        Shareholders: 500
        Year Ended: 2026
        Report Title: Annual Business Report
        """,
        "expected_type": "Annual Report",
        "expected_category": "Reports",
        "expected_fields": {}
    },
    {
        "name": "Bank Statement",
        "text": """
        BANK STATEMENT
        Bank Name: ABC Bank
        Account Holder: Priya Sharma
        Opening Balance: 10000
        Closing Balance: 15000
        Transaction Date: 01-12-2026
        """,
        "expected_type": "Bank Statement",
        "expected_category": "Banking",
        "expected_fields": {
            "bank_name": "ABC Bank",
            "account_holder": "Priya Sharma",
            "opening_balance": "10000"
        }
    },
    {
        "name": "Credit Card Statement",
        "text": """
        CREDIT CARD STATEMENT
        Credit Card Number: XXXX1234
        Total Amount Due: 5000
        Minimum Amount Due: 500
        Cardholder: Priya Sharma
        """,
        "expected_type": "Credit Card Statement",
        "expected_category": "Banking",
        "expected_fields": {
            "account_holder": "Priya Sharma",
            "total_amount_due": "5000"
        }
    },
    {
        "name": "Loan Statement",
        "text": """
        LOAN STATEMENT
        Loan Account: LN-101
        Outstanding Principal: 250000
        Loan Balance: 240000
        EMI: 12000
        """,
        "expected_type": "Loan Statement",
        "expected_category": "Banking",
        "expected_fields": {}
    },
    {
        "name": "Rental Agreement",
        "text": """
        RENTAL AGREEMENT
        Landlord: Raj Kumar
        Tenant: Priya Sharma
        Security Deposit: 50000
        Monthly Rent: 12000
        Agreement Date: 01-12-2026
        """,
        "expected_type": "Rental Agreement",
        "expected_category": "Legal and Administrative",
        "expected_fields": {
            "agreement_date": "01-12-2026"
        }
    },
    {
        "name": "Contract",
        "text": """
        CONTRACT AGREEMENT
        Agreement Between: ABC Technologies and XYZ Solutions
        Terms and Conditions: Both parties agree
        Effective Date: 01-12-2026
        """,
        "expected_type": "Contract",
        "expected_category": "Legal and Administrative",
        "expected_fields": {
            "agreement_date": "01-12-2026"
        }
    },
    {
        "name": "Lab Report",
        "text": """
        LABORATORY REPORT
        Patient Name: Priya Sharma
        Hospital Name: City Hospital
        Doctor Name: Dr. Kumar
        Test Result: Normal
        Reference Range: 10-20
        Report Date: 01-12-2026
        """,
        "expected_type": "Lab Report",
        "expected_category": "Healthcare",
        "expected_fields": {
            "patient_name": "Priya Sharma",
            "hospital_name": "City Hospital",
            "doctor_name": "Dr. Kumar"
        }
    },
    {
        "name": "Prescription",
        "text": """
        MEDICAL PRESCRIPTION
        Patient Name: Priya Sharma
        Doctor Name: Dr. Kumar
        Prescribed Medication: Example medicine
        Dosage: As directed
        """,
        "expected_type": "Prescription",
        "expected_category": "Healthcare",
        "expected_fields": {
            "patient_name": "Priya Sharma",
            "doctor_name": "Dr. Kumar"
        }
    },
    {
        "name": "Hospital Bill",
        "text": """
        HOSPITAL BILL
        Patient Bill: HB-100
        Hospital Charges: 25000
        Room Charges: 5000
        Patient Name: Priya Sharma
        Hospital Name: City Hospital
        """,
        "expected_type": "Hospital Bill",
        "expected_category": "Healthcare",
        "expected_fields": {
            "patient_name": "Priya Sharma",
            "hospital_name": "City Hospital"
        }
    },
    {
        "name": "Discharge Summary",
        "text": """
        DISCHARGE SUMMARY
        Patient Name: Priya Sharma
        Hospital Name: City Hospital
        Date of Admission: 25-11-2026
        Date of Discharge: 30-11-2026
        Discharge Diagnosis: Recovered
        """,
        "expected_type": "Discharge Summary",
        "expected_category": "Healthcare",
        "expected_fields": {
            "patient_name": "Priya Sharma",
            "hospital_name": "City Hospital"
        }
    },
    {
        "name": "Unknown Document",
        "text": """
        Personal Notes
        Today I learned something new.
        This is a simple personal note.
        """,
        "expected_type": "General Document",
        "expected_category": "General",
        "expected_fields": {}
    }
]


def run_tests():
    passed = 0
    failed = 0

    print("\nDOCUMENT CLASSIFICATION AND EXTRACTION TESTS")
    print("=" * 65)

    for test in TEST_CASES:
        result = extract_document_information(test["text"])

        document_type = result["document_type"]
        category = result["document_category"]
        information = result["extracted_information"]

        errors = []

        if document_type != test["expected_type"]:
            errors.append(
                f"Type expected {test['expected_type']}, got {document_type}"
            )

        if category != test["expected_category"]:
            errors.append(
                f"Category expected {test['expected_category']}, got {category}"
            )

        for field, expected_value in test["expected_fields"].items():
            actual_value = information.get(field)

            if actual_value != expected_value:
                errors.append(
                    f"{field}: expected {expected_value!r}, got {actual_value!r}"
                )

        if errors:
            failed += 1
            print(f"\n[FAIL] {test['name']}")
            for error in errors:
                print(f"  - {error}")
        else:
            passed += 1
            print(f"\n[PASS] {test['name']} -> {document_type}")

    # Empty input test
    empty_result = extract_document_information("")

    if (
        empty_result["document_type"] == "General Document"
        and empty_result["document_category"] == "General"
        and empty_result["extracted_information"] == {}
    ):
        passed += 1
        print("\n[PASS] Empty Document")
    else:
        failed += 1
        print("\n[FAIL] Empty Document")

    print("\n" + "=" * 65)
    print(f"TOTAL TESTS : {passed + failed}")
    print(f"PASSED      : {passed}")
    print(f"FAILED      : {failed}")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
