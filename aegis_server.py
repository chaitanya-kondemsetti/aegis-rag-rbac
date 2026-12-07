
import os
from pathlib import Path

import chromadb
from mcp.server.fastmcp import FastMCP

BASE_DIR = Path(__file__).resolve().parent

ROLES = ["hr", "manager", "finance", "employee"]

# Role is configured outside Claude's conversation.
ROLE = os.environ.get("AEGIS_ROLE", "employee").lower()

if ROLE not in ROLES:
    raise RuntimeError(f"Invalid AEGIS_ROLE: {ROLE}")

client = chromadb.PersistentClient(
    path=str(BASE_DIR / "db")
)

collection = client.get_collection("aegis")

mcp = FastMCP("Aegis Enterprise RAG")


@mcp.tool()
def search_company_docs(question: str) -> list[str]:
    """
    Search company documents using role-based access control.
    Only documents accessible to the configured role are retrieved.
    """

    question = question.strip()

    if not question:
        return ["Please provide a valid question."]

    result = collection.query(
        query_texts=[question],
        n_results=min(5, collection.count()),
        where={f"role_{ROLE}": True},
        include=["documents", "metadatas", "distances"]
    )

    documents = result.get("documents", [[]])[0]

    if not documents:
        return ["No relevant accessible documents found."]

    return documents


@mcp.tool()
def get_current_role() -> str:
    """Return the role configured for this MCP server."""
    return ROLE


if __name__ == "__main__":
    mcp.run()
