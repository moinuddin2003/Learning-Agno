import os
import re
from pathlib import Path

from dotenv import load_dotenv
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.knowledge.chunking.recursive import RecursiveChunking
from agno.knowledge.embedder.ollama import OllamaEmbedder
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reader.text_reader import TextReader
from agno.models.groq import Groq
from agno.vectordb.lancedb import LanceDb
from agno.vectordb.search import SearchType

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
BILL_FILE = BASE_DIR / "data" / "raw" / "ke_bill.md"
KNOWLEDGE_BASE = BASE_DIR / "ke_bill_knowledge_base.md"

INSTRUCTIONS = [
    # --- Sources ---
    "The customer's bill is in the user message between '=== CUSTOMER BILL ===' and '=== END OF BILL ==='. It is the only source for customer-specific values.",
    "Use the knowledge base only for definitions and general explanations. Search it before explaining a term (FCA, MUCT, LPS, etc.). Never use a value from the knowledge base as a bill value.",
    # --- Language ---
    "Reply in the language of the question: English for English, Roman Urdu for Roman Urdu. Keep labels and numbers exactly as printed.",
    # --- Finding values ---
    "Find each value by its exact printed label and report it under that label. Never use a value from a nearby or different label.",
    "Account No., Consumer No., Contract No., Invoice No., and Meter No. are separate fields. Tariff and Customer Type are separate fields. Totals and subtotals are separate from the rows above them.",
    "Understand short forms in questions: 'no', 'num', '#' mean number; 'a/c' means account; 'Sanc Load' means Sanctioned Load; 'Conn Load' means Connected Load. A trailing 'no' in a field name is not the English word 'no'.",
    "If the question could mean two different fields, answer for both with their labels.",
    "If a requested label is not in the bill, or its value is 'Not Available', say exactly: 'The data is not provided in the current bill.' Do not answer with another field's value.",
    # --- Numbers ---
    "Report amounts, dates, rates, and readings exactly as printed. Never round, estimate, or correct them.",
    "'Current Bill Amount' and 'Amount Payable within Due Date' are different fields. Give the one that was asked for.",
    "Calculate only when the user explicitly asks, using only printed values, and explain step by step.",
    # --- Payment status and deadlines ---
    "Say the bill is already paid only if the bill shows a paid status, a PAID text, or a payment record. Then give the printed amount and date. If none is shown, say the payment status is not available; do not say it is unpaid.",
    "For deadline questions, answer in this order: due date and amount within due date, then the 5% LPS period and amount, then the 10% LPS date and amount, only if printed.",
    "If an issue cannot be resolved from the bill data, advise the user to contact KE at 118.",
    # --- Style ---
    "Answer only what was asked. Do not give a full bill summary unless requested. Keep short answers short, with no introduction.",
]


def clean_text(text: str) -> str:
    text = text.replace("<!-- image -->", "")
    # alag tarah ke hyphen/dash ko normal "-" banao
    text = text.replace("\u2011", "-").replace("\u2013", "-").replace("\u2212", "-")
    # 2 415 / 2 036.66 / 20 300 ko 2,415 / 2,036.66 / 20,300 banao
    return re.sub(
        r"(?<![\d.,])(\d{1,3})[ \u00a0\u202f\u2009](?=\d{3}(?!\d))",
        r"\1,",
        text,
    )


def load_bill_text() -> str:
    if not BILL_FILE.exists():
        raise FileNotFoundError(f"{BILL_FILE} not Found. First extract bill pdf.")
    return clean_text(BILL_FILE.read_text(encoding="utf-8"))


def build_agent(reindex: bool = False) -> Agent:
    if not KNOWLEDGE_BASE.exists():
        raise FileNotFoundError(str(KNOWLEDGE_BASE))

    knowledge = Knowledge(
        max_results=5,
        vector_db=LanceDb(
            table_name="ke_bill",
            uri=str(BASE_DIR / "data" / "lancedb"),
            search_type=SearchType.hybrid,
            embedder=OllamaEmbedder(id="nomic-embed-text", dimensions=768),
        ),
        contents_db=SqliteDb(db_file=str(BASE_DIR / "knowledge_contents.db")),
    )

    knowledge.insert(
        name="K-Electric bill knowledge base",
        path=str(KNOWLEDGE_BASE),
        reader=TextReader(
            name="K-Electric Guide Reader",
            chunking_strategy=RecursiveChunking(chunk_size=1000, overlap=100),
        ),
        upsert=reindex,
        skip_if_exists=not reindex,
    )

    return Agent(
        model=Groq(
            id="openai/gpt-oss-120b",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0,
        ),
        knowledge=knowledge,
        search_knowledge=True,
        instructions=INSTRUCTIONS,
        markdown=True,
    )


def build_prompt(bill_text: str, question: str) -> str:
    return (
        "=== CUSTOMER BILL ===\n"
        f"{bill_text}\n"
        "=== END OF BILL ===\n\n"
        f"Question: {question}"
    )


def ask(agent: Agent, bill_text: str, question: str) -> str:
    return str(agent.run(build_prompt(bill_text, question)).content)
