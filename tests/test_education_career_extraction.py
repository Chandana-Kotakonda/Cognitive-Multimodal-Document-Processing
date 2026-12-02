
import json
from src.information_extractor import extract_document_information


test_documents = {
    "Marksheet": """
        ABC COLLEGE
        MARKSHEET
        Student Name: Priya Sharma
        Qualification: Bachelor of Computer Applications
        Total Marks: 850
        Percentage: 85%
        Grade: A
        Semester: 5
    """,

    "Transcript": """
        XYZ UNIVERSITY
        ACADEMIC TRANSCRIPT
        Student Name: Rahul Kumar
        Degree: Bachelor of Science
        Course: Computer Science
        Semester: 6
        CGPA: 8.7
    """,

    "Degree Certificate": """
        ABC UNIVERSITY
        DEGREE CERTIFICATE
        This is to certify that Ananya Reddy
        has successfully completed the requirements for
        Bachelor of Computer Applications.
        Certificate Number: DEG2026-1234
        Date of Award: 15 June 2026
    """,

    "Offer Letter": """
        OFFER LETTER
        Dear Arjun Kumar,
        We are pleased to offer you the position of
        Data Analyst at ABC Technologies.
        Date of Joining: 1 January 2027
        Annual Salary: 500000
        Location: Hyderabad
    """,

    "Experience Letter": """
        EXPERIENCE LETTER
        This is to certify that Sneha Reddy
        worked at XYZ Solutions as a Data Analyst.
        Employment Period: January 2024 to December 2026
        Date of Issue: 1 December 2026
    """,

    "Internship Letter": """
        INTERNSHIP LETTER
        This is to certify that Rahul Sharma
        completed an internship at ABC Technologies.
        Internship Role: Python Developer
        Internship Duration: 3 Months
        Start Date: 1 June 2026
        End Date: 31 August 2026
    """
}


for test_name, document_text in test_documents.items():

    print("\n" + "=" * 55)
    print("TEST:", test_name)
    print("=" * 55)

    result = extract_document_information(document_text)

    print(json.dumps(result, indent=4))
