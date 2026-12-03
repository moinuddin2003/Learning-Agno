# extract_bill_docling.py
from pathlib import Path

from agno.knowledge.reader.docling_reader import DoclingReader

pdf_path = "ke_bill.pdf"

reader = DoclingReader(
    output_format="markdown",
)

documents = reader.read(pdf_path)

all_pages = []

for page_no, document in enumerate(documents, start=1):
    content = document.content

    # Image placeholders ko remove kar do.
    # Humein RAG ke liye bill ka text aur tables chahiye.
    content = content.replace("<!-- image -->", "")

    page_content = f"""
<!-- SOURCE_PAGE: {page_no} -->

{content}
""".strip()

    all_pages.append(page_content)

    print(f"\n{'=' * 60}")
    print(f"PAGE / DOCUMENT: {page_no}")
    print(f"{'=' * 60}\n")
    print(page_content)

# Ye file next normalization step mein use hogi
output_path = Path("ke_bill_docling.md")
output_path.write_text(
    "\n\n---\n\n".join(all_pages),
    encoding="utf-8",
)

print(f"\nSaved clean Docling extraction to: {output_path}")
