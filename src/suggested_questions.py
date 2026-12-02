
def generate_suggested_questions(
    extracted_information: dict,
    max_questions: int = 8
) -> list:
    """
    Generate questions dynamically from fields actually extracted
    from the uploaded document.
    """

    if not isinstance(extracted_information, dict):
        return []

    suggestions = []

    for field, value in extracted_information.items():

        if value is None:
            continue

        if isinstance(value, str) and not value.strip():
            continue

        if isinstance(value, (list, dict)) and not value:
            continue

        field_label = field.replace("_", " ").strip()

        if not field_label:
            continue

        question = (
            f"What is the {field_label} mentioned in the document?"
        )

        suggestions.append({
            "question": question,
            "field": field,
            "answer": value
        })

        if len(suggestions) >= max_questions:
            break

    return suggestions
