# AlgoMate for Algorand

AlgoMate is a VS Code extension for developing Algorand smart contracts in PyTeal.
Open the code generator to draft a contract, or use the Python editor for inline
and dropdown completions. The repository also includes a standalone MCP server
that searches Algorand examples using PostgreSQL and pgvector.

[Watch the demo](https://youtu.be/e8IfH2FDAbw?si=VRnxti8MqT8Us8P4) · [View the slides](https://www.canva.com/design/DAGpI6Uph7w/Lh5caAVq_RUpfJLE3NIzIA/edit)

## Recognition

- Featured on the official Algorand website.
- Open-source project built for the Algorand developer ecosystem.
- Contributions, issues, and feature requests are welcome from the community.
   
## Features

### Smart Contract Generation
- **Purpose-based Templates**: Generate contracts for various use cases:
  - Escrow
  - NFT (Non-Fungible Tokens)
  - DAO (Decentralized Autonomous Organizations)
  - DeFi (Decentralized Finance)
  - Voting systems
  - And more...

### Contract Types
- Support for different Algorand contract types:
  - Stateful contracts
  - Stateless contracts
  - Signature-based contracts

### Development Tools
- **AI-Powered Code Completion**: Get intelligent code suggestions as you type
- **Inline Documentation**: Automatic generation of docstrings and documentation
- **Code Improvement Suggestions**: AI-powered code optimization recommendations

### Retrieval and review
AlgoMate uses cosine similarity to retrieve relevant examples. Review generated
code before running it. The deployment helper executes Python locally, so only
deploy code you trust and understand.

### Supported Languages
- Primary language: Python (PyTeal)
- Clean and readable code generation

## Getting Started

### Run the VS Code extension

Use VS Code 1.99 or newer, Node.js 22 or 24, and Python 3.12. From a terminal run

```bash
git clone https://github.com/RSAgr/ByteBandits.git
cd ByteBandits
npm ci
npm run package
python -m venv .venv
```

Activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell or
`source .venv/bin/activate` on macOS and Linux. Then run

```bash
python -m pip install -r requirements-extension.txt
```

1. For Gemini generation and inline suggestions, set `GEMINI_API_KEY` in a local
   `.env` file in the repository root. Keep this file out of version control.
   The default model is `gemini-flash-latest`. To pin a model, set
   `GEMINI_MODEL` to a model ID available to your account in the same file.
   Prompts and code context for these features go to the model provider.
2. Open the repository folder in VS Code. Press **F5** with **Run Extension**
   selected to start the Extension Development Host.
3. In the new window, open the Command Palette and run **Open Algorand Code Generator Panel**.
   The panel should open without a database connection. The first completion
   may download model files.

The extension prefers the repository's `.venv` interpreter and falls back to
`python` on PATH. The legacy `requirements.txt` includes training dependencies
and is unnecessary for this setup.

### Optional knowledge base

The following steps are for standalone search. Use a separate Python 3.12
environment (`python -m venv .venv-pg`) and activate it as above using
`.venv-pg` in place of `.venv`. Start Docker before continuing.

### PostgreSQL vector store (Docker)

The RAG dataset is stored in one PostgreSQL table, `instruction_documents`.
It contains `instruction`, a 384-dimension `instruction_embedding`, `code`, and
`metadata` (`JSONB`). Source fields such as `github_url`, `website_url`,
`file_path`, repository name, or any other JSONL fields are retained in
`metadata`.

1. Copy the PostgreSQL settings from `.env.example` into `.env`, preserving
   existing entries. Set a local database password.
2. Build and start PostgreSQL with pgvector (the image is built locally from
   PostgreSQL's official image for reliable Windows Docker Desktop support):
   ```bash
   docker compose up -d
   ```
3. Install the PostgreSQL importer dependencies, then import and embed the dataset:
   ```bash
   python -m pip install -r requirements-postgres.txt
   python data/load_embeddings_to_postgres.py --input data/samples.jsonl
   ```

### MCP knowledge search

The repository also exposes the PostgreSQL knowledge base to MCP-compatible
AI clients. The `search_algorand_knowledge(query, top_k)` tool combines
PostgreSQL full-text ranking with cosine similarity over the existing
pgvector embeddings, then returns the matching instruction, code, metadata,
and scores. The model or client uses those returned sources to produce its
answer; the MCP server does not call an LLM.

Install the MCP/RAG dependencies in the same Python environment used by the
PostgreSQL database setup, and ensure the database is running and populated:

```bash
python -m pip install -r requirements-mcp.txt
python mcp_server.py
```

The server uses MCP stdio transport and the `POSTGRES_*` variables from `.env`.
Example client configuration (adjust the Python path to your environment):

```json
{
  "mcpServers": {
    "algorand-knowledge": {
      "command": "D:/path/to/ByteBandits/.venv-pg/Scripts/python.exe",
      "args": ["D:/path/to/ByteBandits/mcp_server.py"]
    }
  }
}
```

The first search downloads/loads `all-MiniLM-L6-v2`, the same model used during
ingestion. `top_k` must be between 1 and 20.

The loader is idempotent: importing the same instruction/code pair updates its
embedding and metadata instead of duplicating it. To inspect the data:

```bash
docker compose exec postgres psql -U algomate -d algomate -c "SELECT id, instruction, metadata FROM instruction_documents LIMIT 5;"
```

### Run the search tests

With the MCP dependencies installed, run `python -m unittest discover -s tests -v`.
These tests check the tool schema, input validation and query parameters
without connecting to PostgreSQL or downloading a model.

## 🛠️ Usage

1. Open the Algorand Contract Builder panel using the command palette (`Ctrl+Shift+P` or `Cmd+Shift+P`):
   ```
   Open Algorand Code Generator Panel
   ```

2. Configure your contract:
   - Select the contract purpose
   - Choose the contract type
   - Select the programming language
   - Enter any specific requirements

3. Generate the contract, inspect the output and test it before deployment.

## 🤖 AI Features

### Code Completion
- Get context-aware suggestions by typing `.` after an object
- AI-powered method and property recommendations

### Documentation Generation
- Automatic docstring generation for smart contracts
- Real-time documentation as you code

### Code Improvement
- Get suggestions for optimizing your smart contract code
- Security best practices for Algorand development

## Project Structure

```
ByteBandits/
├── src/                    # TypeScript source code
├── media/                  # Extension assets
├── data/                   # Sample contracts and templates
├── .vscode/                # VS Code configuration
├── .venv/                  # Python virtual environment
├── .gitignore
├── package.json            # Extension manifest
├── requirements.txt        # Python dependencies
└── README.md
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [VS Code Extension API](https://code.visualstudio.com/api)
- Powered by Google's Generative AI and Salesforce's Codegen Model 
- Part of the Algorand Developer Ecosystem

---

Made with ❤️ for organizaton specific AI assistance

