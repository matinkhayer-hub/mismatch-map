# Tools and access

What the project needed, what was already available, and what was added.

| Need | What was used | Added? |
|---|---|---|
| Search papers and read abstracts | Europe PMC and Crossref public APIs, called with small scripts | No |
| Abstracts missing from PubMed | OpenAlex public API | No |
| Full text of open papers | Europe PMC and NCBI public full-text services | No |
| Lecture transcripts | `youtube-transcript-api` in a temporary environment outside this repo | Temporary only |
| PDF text | `pypdf` in the same temporary environment | Temporary only |
| Project licenses and activity | GitHub public API | No |
| Web interface | `streamlit` | Yes, app dependency |
| Claim files | `PyYAML` | Yes, app dependency |
| Tests | `pytest` | Yes, development dependency |
| Browser check and screenshots | A local browser | No |

**No connector, plugin or custom MCP server was added.** The public APIs for Crossref, Europe PMC, OpenAlex and PubMed
work without an account, so a custom connector would only have added code to maintain.

No API key or account is needed for any step, and no personal contact address was sent to these services.
