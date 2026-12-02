
import pdfplumber
import pandas as pd


def extract_tables_from_pdf(file_path: str) -> dict:
    """
    Extract tables from a PDF and return them as Pandas DataFrames.
    """

    extracted_tables = []

    try:
        with pdfplumber.open(file_path) as pdf:

            for page_number, page in enumerate(pdf.pages, start=1):

                tables = page.extract_tables()

                for table_index, table in enumerate(tables, start=1):

                    if not table or len(table) < 2:
                        continue

                    # Use the first row as column headers
                    headers = [
                        str(header).strip() if header else f"Column_{i + 1}"
                        for i, header in enumerate(table[0])
                    ]

                    # Convert remaining rows into a DataFrame
                    dataframe = pd.DataFrame(
                        table[1:],
                        columns=headers
                    )

                    # Remove completely empty rows
                    dataframe = dataframe.dropna(how="all")

                    if dataframe.empty:
                        continue

                    extracted_tables.append({
                        "page_number": page_number,
                        "table_number": table_index,
                        "data": dataframe
                    })

        if not extracted_tables:
            return {
                "success": False,
                "message": "No tables found in the PDF.",
                "tables": []
            }

        return {
            "success": True,
            "message": f"Successfully extracted {len(extracted_tables)} table(s).",
            "tables": extracted_tables
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Table extraction failed: {error}",
            "tables": []
        }
