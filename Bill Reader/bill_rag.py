from pathlib import Path
import os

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


# -------------------------------------------------------------------
# Paths
# -------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent

BILL_MARKDOWN = BASE_DIR / "normalized_bill.md"
KNOWLEDGE_BASE = BASE_DIR / "ke_bill_knowledge_base.md"

LANCEDB_URI = str(BASE_DIR / "data" / "lancedb")
CONTENTS_DB_FILE = str(BASE_DIR / "knowledge_contents.db")

load_dotenv(BASE_DIR.parent / ".env")


# -------------------------------------------------------------------
# Knowledge base + embeddings
# -------------------------------------------------------------------
knowledge = Knowledge(
    max_results=10,
    vector_db=LanceDb(
        table_name="ke_bill",
        uri=LANCEDB_URI,
        search_type=SearchType.hybrid,
        embedder=OllamaEmbedder(
            id="nomic-embed-text",
            dimensions=768,
        ),
    ),
    contents_db=SqliteDb(db_file=CONTENTS_DB_FILE),
)


def embed_documents(force: bool = False) -> None:
    required_files = [BILL_MARKDOWN, KNOWLEDGE_BASE]

    missing = [str(path) for path in required_files if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing required files:\n" + "\n".join(missing))

    # Har markdown file ko meaningful chunks mein split karega
    reader = TextReader(
        name="K-Electric Markdown Reader",
        chunking_strategy=RecursiveChunking(
            chunk_size=300,
            overlap=50,
        ),
    )

    knowledge.insert(
        name="K-Electric normalized bill",
        path=str(BILL_MARKDOWN),
        description="Exact values extracted from the user's K-Electric bill.",
        metadata={
            "document_type": "bill",
            "language": "english",
        },
        reader=reader,
        upsert=force,
        skip_if_exists=not force,
    )

    knowledge.insert(
        name="K-Electric bill knowledge base",
        path=str(KNOWLEDGE_BASE),
        description="Definitions and rules for K-Electric residential bills.",
        metadata={
            "document_type": "knowledge_base",
            "language": "english",
        },
        reader=reader,
        upsert=force,
        skip_if_exists=not force,
    )


# -------------------------------------------------------------------
# Search function
# -------------------------------------------------------------------
# def search(query: str, max_results: int = 4) -> list[dict]:
#     results = knowledge.search(
#         query=query,
#         max_results=max_results,
#     )

#     retrieved = []

#     for document in results:
#         item = document.to_dict()
#         content = item.get("content")

#         # Bohat lamba context model ko na bhejo
#         if isinstance(content, str):
#             item["content"] = content[:1800]

#         retrieved.append(item)

#     return retrieved


# -------------------------------------------------------------------
# LLM agent
# Note: knowledge=knowledge aur knowledge_retriever yahan required nahi,
# kyunke hum answer_question() mein khud search kar rahe hain.
# -------------------------------------------------------------------
agent = Agent(
    model=Groq(
        id="openai/gpt-oss-120b",
        api_key=os.getenv("GROQ_API_KEY"),
    ),
    knowledge=knowledge,
    # Har user question par relevant bill/guide chunks context mein add honge
    add_knowledge_to_context=True,
    # Model ko optional search tool na do; retrieval already automatic hai
    search_knowledge=False,
    instructions=[
        "Answer in English unless the user asks the question in Roman.",
        "Use only the provided bill knowledge context.",
        "For user-specific answers, use exact values from the normalized bill.",
        "For general explanations, use the K-Electric knowledge-base text.",
        "Never invent an amount, date, meter value, reading, rate, or status.",
        (
            "If the provided bill context does not contain the answer, clearly say "
            "that the value or explanation is not available in the bill data."
        ),
        "For printed bill amounts, report the amount exactly as printed.",
        "Answer only what the user asks; do not provide a full bill summary unless requested.",
        "Keep short answers concise.",
        "When a calculation is requested, explain it step by step.",
    ],
    markdown=True,
)


# -------------------------------------------------------------------
# Always search first, then answer
# -------------------------------------------------------------------
def answer_question(question: str) -> str:
    response = agent.run(question)
    return str(response.content)


# -------------------------------------------------------------------
# App
# -------------------------------------------------------------------
def main() -> None:
    embed_documents()

    print("\nIndexed and ready.")
    print("\nK-Electric Bill Bot")
    print("Roman ya English mein sawal poochein.")
    print("Exit ke liye: quit, exit, ya bye\n")

    while True:
        try:
            question = input("Sawal: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break

        if not question:
            continue

        if question.lower() in {"quit", "exit", "bye"}:
            print("Bye.")
            break

        print("\n" + answer_question(question) + "\n")


if __name__ == "__main__":
    main()
