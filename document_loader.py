
from pathlib import Path

# Find the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# College information file
DOCUMENT_PATH = BASE_DIR / "documents" / "college_info.txt"


def load_document(file_path=DOCUMENT_PATH):

    if not file_path.exists():
        raise FileNotFoundError(
            f"College information file not found: {file_path}"
        )

    text = file_path.read_text(encoding="utf-8")

    if not text.strip():
        raise ValueError("The college information file is empty.")

    return text


def create_chunks(text, chunk_size=1000, overlap=150):

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []
    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        # Prefer ending at a line break
        if end < len(text):
            boundary = text.rfind("\n", start + chunk_size // 2, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


if __name__ == "__main__":

    print("Loading CMS college information...")

    try:
        document = load_document()

        print("Document loaded successfully!")

        chunks = create_chunks(document)

        print("Total chunks created:", len(chunks))

        print("\nFirst chunk preview:\n")
        print(chunks[0])

    except (FileNotFoundError, ValueError) as error:
        print("Error:", error)
