# 1. Markdown and grep only

Accepted, 2026-12-25.

**Decision:** the catalog is one markdown file, searched with grep. No MCP server, database, embeddings or extra model.

**Why:** all four agents can already read files and run grep. A person can read and fix the same file. A few hundred lines is far below the size where a search engine helps.

**Cost:** a match depends on the words in each line, so we write the descriptions ourselves and add search words.
