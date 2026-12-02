
from src.table_extractor import extract_tables_from_pdf


pdf_path = "data/sample_documents/table_invoice.pdf"

result = extract_tables_from_pdf(pdf_path)

print("Success:", result["success"])
print("Message:", result["message"])

for table in result["tables"]:
    print("\nPage:", table["page_number"])
    print("Table:", table["table_number"])
    print(table["data"])
