
import re


STOP_WORDS = {
    "the", "is", "are", "was", "were", "a", "an", "and",
    "or", "but", "in", "on", "at", "to", "of", "for",
    "with", "by", "from", "as", "this", "that", "it",
    "what", "who", "when", "where", "which", "how",
    "does", "do", "did", "can", "could", "would",
    "tell", "me", "about", "please", "document",
    "information", "explain", "describe", "summarize",
    "summary", "give", "provide", "mentioned"
}

OVERVIEW_QUESTIONS = {
    "about", "overview", "purpose", "main", "topic",
    "subject", "content", "summary", "describe", "explain"
}


def extract_keywords(text: str) -> set:
    """Extract meaningful keywords from text."""

    return {
        word
        for word in re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())
        if word not in STOP_WORDS and len(word) > 1
    }


def clean_document_text(text: str) -> str:
    """Remove embedded question-answer sections."""

    text = text.replace("\r\n", "\n").replace("\r", "\n")

    text = re.split(
        r"(?im)^\s*(?:question\s+answering|questions?\s+and\s+answers?|q\s*&\s*a)\s+section\s*:?\s*$",
        text,
        maxsplit=1
    )[0]

    return text.strip()


def split_sentences(text: str) -> list:
    """Split cleaned document text into sentences or lines."""

    text = clean_document_text(text)

    parts = re.split(r"(?<=[.!?])\s+|\n+", text)

    return [
        part.strip()
        for part in parts
        if part.strip()
    ]


def answer_document_question(
    document_text: str,
    question: str
) -> dict:
    """Answer questions using extracted fields and document text."""

    if not document_text or not document_text.strip():
        return {
            "success": False,
            "message": "No document text available.",
            "answer": ""
        }

    if not question or not question.strip():
        return {
            "success": False,
            "message": "Please enter a question.",
            "answer": ""
        }

    try:
        question_words = extract_keywords(question)

        # Handle general overview questions.
        if (
            not question_words
            or question_words.intersection(OVERVIEW_QUESTIONS)
        ):
            sentences = split_sentences(document_text)

            meaningful_sentences = [
                sentence for sentence in sentences
                if len(extract_keywords(sentence)) >= 3
            ]

            if not meaningful_sentences:
                return {
                    "success": False,
                    "message": "No meaningful content found in the document.",
                    "answer": ""
                }

            return {
                "success": True,
                "message": "Document overview generated from extracted text.",
                "answer": " ".join(meaningful_sentences[:4])
            }

        # First check structured extracted information.
        from src.information_extractor import extract_document_information

        document_result = extract_document_information(document_text)

        extracted_information = document_result.get(
            "extracted_information", {}
        )

        field_matches = []

        for field, value in extracted_information.items():

            if value is None or not str(value).strip():
                continue

            field_words = set(
                re.findall(r"[a-zA-Z0-9]+", field.lower())
            )

            common_words = question_words.intersection(field_words)

            if common_words:
                score = len(common_words)
                coverage = score / max(len(field_words), 1)

                field_matches.append(
                    (score, coverage, field, value)
                )

        if field_matches:

            field_matches.sort(
                key=lambda item: (item[0], item[1]),
                reverse=True
            )

            best_match = field_matches[0]

            # Avoid choosing arbitrarily when multiple fields
            # have exactly the same relevance.
            if (
                len(field_matches) == 1
                or best_match[:2] != field_matches[1][:2]
            ):
                return {
                    "success": True,
                    "message": "Answer found in extracted document information.",
                    "answer": str(best_match[3])
                }

        # If no reliable field match exists, search document text.
        sentences = split_sentences(document_text)

        scored_sentences = []

        for index, sentence in enumerate(sentences):

            sentence_words = extract_keywords(sentence)
            common_words = question_words.intersection(sentence_words)

            if common_words:

                score = len(common_words)
                coverage = score / max(len(question_words), 1)

                scored_sentences.append(
                    (coverage, score, index, sentence)
                )

        if not scored_sentences:
            return {
                "success": False,
                "message": "The answer was not found in the document.",
                "answer": ""
            }

        scored_sentences.sort(
            key=lambda item: (item[0], item[1]),
            reverse=True
        )

        best_match = scored_sentences[0]

        # Require a reasonable keyword match instead of returning
        # an arbitrary sentence based on one common word.
        if best_match[0] < 0.5:
            return {
                "success": False,
                "message": "The answer was not found confidently in the document.",
                "answer": ""
            }

        return {
            "success": True,
            "message": "Relevant information found in the document.",
            "answer": best_match[3]
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Question answering failed: {error}",
            "answer": ""
        }
