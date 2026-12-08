# extract_bill.py
from pathlib import Path
from agno.tools.docling import DoclingTools

pdf_path = Path("ke_bill.pdf")
bill_id = pdf_path.stem

docling = DoclingTools(
    pdf_enable_ocr=True,
    pdf_ocr_engine="easyocr",
    pdf_ocr_lang=["en"],
    pdf_force_full_page_ocr=True,
    pdf_enable_table_structure=True,
    pdf_enable_picture_description=False,
    pdf_document_timeout=120.0,
)

# Direct conversion: no Agent, Groq model, API key, or prompt required.
raw_markdown = docling.convert_to_markdown(
    source=str(pdf_path),
    raises_on_error=True,
)

raw_output = Path("data/raw")
raw_output.mkdir(parents=True, exist_ok=True)
(raw_output / f"{bill_id}.md").write_text(raw_markdown, encoding="utf-8")
