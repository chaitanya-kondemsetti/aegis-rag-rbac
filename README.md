# Aegis RAG + RBAC

### Role-filtered company document search through Claude Desktop — local retrieval, explicit access rules, and MCP tools.

Aegis is a small, local Retrieval-Augmented Generation (RAG) project that connects Claude Desktop to a ChromaDB index through the Model Context Protocol (MCP). It searches a sample company document set while enforcing a configured role filter for every retrieval request.

The included documents are intentionally marked **FICTIONAL DEMO DATA**. This repository is a learning and integration example, not a production HR or payroll system.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [How It Works](#how-it-works)
- [Access Model](#access-model)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [macOS](#macos)
  - [Windows](#windows)
- [Run the Indexer](#run-the-indexer)
- [Configure Claude Desktop](#configure-claude-desktop)
- [Usage](#usage)
- [MCP Tool Reference](#mcp-tool-reference)
- [Configuration](#configuration)
- [Command-Line Pipeline](#command-line-pipeline)
- [Design Notes and Limitations](#design-notes-and-limitations)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

Large language models are useful for exploring internal knowledge, but retrieval must respect the access rules attached to that knowledge. Aegis keeps the role decision outside the conversation and applies it inside the MCP server:

1. Text files are grouped into folders by access policy.
2. `create_db.py` reads the files and stores them in a local ChromaDB collection.
3. Each record receives boolean metadata flags such as `role_hr` and `role_employee`.
4. `aegis_server.py` reads `AEGIS_ROLE` when it starts.
5. Every search applies a ChromaDB metadata filter for that configured role.
6. Claude Desktop receives only the matching document content through MCP.

The role is process-level configuration. It is not selected by the user through a prompt and cannot be changed by asking Claude to use a different role.

## Features

- 🔎 Semantic company-document search with ChromaDB.
- 🔐 Role-filtered retrieval for `hr`, `manager`, `finance`, and `employee`.
- 🧩 Claude Desktop integration through a local stdio MCP server.
- 🛠️ Two MCP tools: search accessible documents and inspect the active role.
- 🔄 Repeatable indexing that upserts current files and removes stale records.
- 💻 Python 3.12 setup instructions for macOS and Windows.
- 📦 No application database or virtual environment committed to the repository.
- 🧪 Fictional sample data for safe local testing.

## How It Works

```mermaid
flowchart LR
    A[Role-separated .txt files] --> B[create_db.py]
    B --> C[(ChromaDB ./db)]
    Q[Claude question] --> D[aegis_server.py]
    R[AEGIS_ROLE] --> D
    C --> D
    D --> E[Role-filtered MCP results]
    E --> F[Claude Desktop]
```

| Stage | Detail |
| --- | --- |
| Documents | Plain-text files under `everyone/`, `reviews/`, `salary/`, and `hr_only/` |
| Indexing | `create_db.py` creates or refreshes the `aegis` ChromaDB collection |
| Metadata | Each document receives one boolean access flag per supported role |
| Retrieval | `search_company_docs` queries only records allowed for `AEGIS_ROLE` |
| Integration | Claude Desktop launches `aegis_server.py` over stdio MCP |

## Access Model

| Directory | Accessible roles |
| --- | --- |
| `everyone/` | `hr`, `manager`, `finance`, `employee` |
| `reviews/` | `hr`, `manager` |
| `salary/` | `hr`, `finance` |
| `hr_only/` | `hr` |

The included corpus contains 19 documents: 8 general documents, 5 reviews, 5 salary documents, and 1 HR-only document.

## Tech Stack

| Layer | Technology |
| --- | --- |
| Language | Python 3.12 |
| MCP server | `mcp` / FastMCP |
| Vector store | ChromaDB persistent client |
| Embeddings | ChromaDB's default local embedding function |
| Client | Claude Desktop |
| Transport | Local standard input/output (stdio) |

## Project Structure

```text
.
├── create_db.py          # Builds or refreshes the local ChromaDB index
├── aegis_server.py       # MCP server and role-filtered search tools
├── requirements.txt      # Tested Python dependencies
├── LICENSE               # MIT License
├── .gitignore            # Excludes db, virtualenvs, caches, and secrets
│
├── everyone/             # Visible to every supported role
├── reviews/              # Visible to HR and managers
├── salary/               # Visible to HR and finance
└── hr_only/              # Visible only to HR
```

`db/` is generated beside the scripts by `create_db.py`. It is intentionally ignored by Git and is not included in the release archive.

## Getting Started

### Prerequisites

- Python **3.12**. The tested environment used Python 3.12.16.
- Claude Desktop with local MCP server support.
- Git, if you are cloning the repository.
- Internet access for dependency installation and the first local embedding-model download.

This project does not require a Claude API key. Claude Desktop is the client; the indexer and MCP server run locally.

### macOS

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>

# 2. Create and activate a Python 3.12 environment
python3.12 --version
python3.12 -m venv .venv
source .venv/bin/activate

# 3. Install the tested dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. Build the local document index
python create_db.py
```

For later terminal sessions:

```bash
cd /absolute/path/to/<your-repository>
source .venv/bin/activate
```

### Windows

Open PowerShell in the repository folder:

```powershell
# 1. Clone the repository
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>

# 2. Create and activate a Python 3.12 environment
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install the tested dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. Build the local document index
python create_db.py
```

If PowerShell blocks activation, allow it only for the current window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

The equivalent Command Prompt activation command is:

```bat
.venv\Scripts\activate.bat
```

## Run the Indexer

Run the indexer from the repository root whenever the `.txt` documents or access rules change:

```bash
python create_db.py
```

The script is repeatable. It upserts the current document set and deletes records left over from files that no longer exist. A successful run for the included sample data reports:

```text
Successfully indexed 19 documents.
ChromaDB total documents: 19
```

The first run may download ChromaDB's default local embedding model. No Claude API key is used by this step.

## Configure Claude Desktop

Claude Desktop launches Aegis as a local stdio MCP server. Use absolute paths to the Python executable inside `.venv` and to `aegis_server.py`; do not rely on the desktop application's shell `PATH`.

Close Claude Desktop before editing its configuration. Preserve all existing `mcpServers` entries and add `aegis` inside the existing `mcpServers` object.

### macOS configuration

Edit:

```text
~/Library/Application Support/Claude/claude_desktop_config.json
```

```json
"aegis": {
  "command": "/absolute/path/to/<your-repository>/.venv/bin/python",
  "args": [
    "/absolute/path/to/<your-repository>/aegis_server.py"
  ],
  "env": {
    "AEGIS_ROLE": "employee"
  }
}
```

For example, a repository at `/Users/you/Projects/RBAC` uses:

```text
/Users/you/Projects/RBAC/.venv/bin/python
/Users/you/Projects/RBAC/aegis_server.py
```

### Windows configuration

Edit:

```text
%APPDATA%\Claude\claude_desktop_config.json
```

Use JSON-escaped backslashes and the Windows virtual-environment interpreter:

```json
"aegis": {
  "command": "C:\\absolute\\path\\to\\<your-repository>\\.venv\\Scripts\\python.exe",
  "args": [
    "C:\\absolute\\path\\to\\<your-repository>\\aegis_server.py"
  ],
  "env": {
    "AEGIS_ROLE": "employee"
  }
}
```

Restart Claude Desktop after saving the file. The Aegis tools should appear in a new chat.

## Usage

1. Start Claude Desktop after configuring the MCP server.
2. Ask Claude to use `get_current_role` and report the active role.
3. Ask Claude to use `search_company_docs` for a specific policy or company question.
4. Change `AEGIS_ROLE` in the desktop configuration and restart Claude Desktop to test another role.

Example prompts:

```text
Use get_current_role and tell me which role is active.

Search the company documents for the work-from-home policy.

Search for salary information. Explain whether the active role is allowed to access it.
```

For an access-control check, configure `employee` and ask for a salary document. The server should not retrieve records from `salary/` because that role is not listed for the directory.

## MCP Tool Reference

The server name is `Aegis Enterprise RAG` and it exposes two tools over stdio:

| Tool | Input | Output |
| --- | --- | --- |
| `search_company_docs` | `question: string` | Up to five accessible document strings, or a no-results message |
| `get_current_role` | None | The configured role string |

The search tool trims the question, rejects empty input, applies the role metadata filter, and returns the most relevant accessible documents from the `aegis` collection.

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `AEGIS_ROLE` | `employee` | Role used for document filtering; accepted values are `hr`, `manager`, `finance`, and `employee` |

The ChromaDB path is not configurable in the current application. It is always `./db` relative to the directory containing `aegis_server.py` and `create_db.py`.

## Command-Line Pipeline

The project is primarily used through Claude Desktop, but the two Python files can be run directly.

Build or refresh the index:

```bash
python create_db.py
```

Start the MCP server manually:

```bash
python aegis_server.py
```

For a direct local smoke test on macOS or Linux:

```bash
AEGIS_ROLE=employee python -c "import aegis_server; print('role:', aegis_server.get_current_role()); print(aegis_server.search_company_docs('work from home policy'))"
```

For PowerShell:

```powershell
$env:AEGIS_ROLE = "employee"
python -c "import aegis_server; print('role:', aegis_server.get_current_role()); print(aegis_server.search_company_docs('work from home policy'))"
```

## Design Notes and Limitations

This repository demonstrates application-level filtering; it is not a production authorization system.

- The active role comes from a local environment variable. Anyone who can edit the Claude Desktop configuration, run the process, or modify the source can change the role.
- There is no user authentication, identity verification, authorization service, audit trail, rate limiting, encryption-at-rest policy, or multi-tenant isolation.
- The ChromaDB metadata filter is the server's access-control mechanism. It is not a cryptographic boundary.
- The generated `db/` directory should be protected like the source documents if real data is ever used.
- Prompt injection and downstream data-handling risks are outside this demo's controls.
- Replace the fictional sample documents and add production-grade controls before using real salary, performance, HR, or other confidential data.

## Roadmap

- [ ] Add automated unit tests for every role and directory combination.
- [ ] Add authenticated user-to-role mapping instead of a process environment variable.
- [ ] Add audit logging for searches and denied document categories.
- [ ] Add configurable ChromaDB paths and deployment settings.
- [ ] Add a production deployment profile with encrypted storage and operational monitoring.

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-change`.
3. Keep document access rules and README examples synchronized with code changes.
4. Run `python create_db.py` and a direct smoke test before opening a pull request.
5. Commit and push your branch, then open a pull request with a concise description.

Please do not commit `.venv/`, `db/`, secrets, or real confidential documents.

## License

Distributed under the [MIT License](LICENSE).

The bundled text files are fictional demo data included for testing the example.

---

Built with Python, ChromaDB, FastMCP, and Claude Desktop.
