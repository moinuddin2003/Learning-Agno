# extract_bill.py
from pathlib import Path
from agno.agent import Agent
from agno.tools.docling import DoclingTools
from agno.models.groq import Groq
from dotenv import load_dotenv
import os


load_dotenv()

pdf_path = Path("ke_bill.pdf")
bill_id = pdf_path.stem

ocr_agent = Agent(
    model=Groq(
        id="openai/gpt-oss-120b",
        api_key=os.getenv("GROQ_API_KEY"),
    ),
    tools=[
        DoclingTools(
            pdf_enable_ocr=True,
            pdf_ocr_engine="easyocr",
            pdf_ocr_lang=["en"],
            pdf_force_full_page_ocr=True,
            pdf_enable_table_structure=True,
            pdf_enable_picture_description=False,
            pdf_document_timeout=120.0,
        )
    ],
    description=(
        "Convert the supplied K-Electric PDF bill to Markdown. "
        "Preserve headings, table rows, amounts, dates, and identifiers."
    ),
)

result = ocr_agent.run(f"Convert to Markdown: {pdf_path}")
raw_markdown = str(result.content)

raw_output = Path("data/raw")
raw_output.mkdir(parents=True, exist_ok=True)
(raw_output / f"{bill_id}.md").write_text(raw_markdown, encoding="utf-8")
