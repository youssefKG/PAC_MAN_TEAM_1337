from typing import Annotated
query: str = "hello vllm what the configuration"

terms: list[str] = list(query.split())

class Document:
    pass
documents_scores: dict[Document, Annotated[float, "document score"]] = dict()

invert_index: dict[str, dict[Document, int]] = dict()


def calculate_tf() -> int:
    return 0

def calculate_idf() -> int:
    return 0
for term in terms:
    if term not in invert_index:
        continue
    for document, term_frequency in invert_index[term].items():
        if document not in documents_scores:
            documents_scores[document] = 0.
        documents_scores[document] += calculate_tf() * calculate_idf()

documents: list[tuple[Document, float]] = [
        (document, score) for document, score in documents_scores.items()
]
documents.sort(documents, key=lambda _, score: score)
[document for document, _ in documents[:5]]

