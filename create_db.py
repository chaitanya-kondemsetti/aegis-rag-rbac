
from pathlib import Path
import chromadb

BASE_DIR = Path(__file__).resolve().parent

ROLES = ["hr", "manager", "finance", "employee"]

ACCESS = {
    "everyone": ROLES,
    "reviews": ["hr", "manager"],
    "salary": ["hr", "finance"],
    "hr_only": ["hr"],
}

client = chromadb.PersistentClient(
    path=str(BASE_DIR / "db")
)

collection = client.get_or_create_collection(
    name="aegis"
)

documents = []
ids = []
metadatas = []

for folder, allowed_roles in ACCESS.items():
    folder_path = BASE_DIR / folder

    if not folder_path.exists():
        raise FileNotFoundError(
            f"Missing document folder: {folder_path}"
        )

    for file in folder_path.glob("*.txt"):
        ids.append(f"{folder}_{file.stem}")
        documents.append(file.read_text(encoding="utf-8"))

        metadatas.append({
            "source": str(file.relative_to(BASE_DIR)),
            **{
                f"role_{role}": role in allowed_roles
                for role in ROLES
            }
        })

if not documents:
    raise RuntimeError("No documents found.")

# Remove stale documents from an earlier indexing run.
existing = collection.get()
existing_ids = set(existing["ids"])
current_ids = set(ids)

stale_ids = list(existing_ids - current_ids)

if stale_ids:
    collection.delete(ids=stale_ids)

# Insert or update documents.
collection.upsert(
    ids=ids,
    documents=documents,
    metadatas=metadatas
)

print(f"Successfully indexed {len(documents)} documents.")
print(f"ChromaDB total documents: {collection.count()}")
