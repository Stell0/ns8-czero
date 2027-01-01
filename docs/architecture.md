# C0 architecture and knowledge flow

C0 combines a reusable Python Core, a reference REST/MCP application, a Vue 3/Nebula website and NethServer 8 lifecycle/settings. PostgreSQL stores authoritative state; pgvector supports optional vector retrieval. Retained current original files use the instance's file storage. There is no separate graph database.

[The README system diagram](../README.md#how-c0-works) shows the service boundary. [BYOA](byoa.md) explains external agent connections. The diagrams below describe implemented operations, not a deployment or default-on rollout.

## Knowledge model

```mermaid
flowchart TB
    Space[Shared or protected space] --> Sources[Logical source documents]
    Sources --> Generation[One current complete generation]
    Generation --> Body[Extracted full text]
    Body --> Passages[Exact passages with hashes and offsets]
    Space --> Wiki[Wiki pages and current revisions]
    Wiki -. Cite .-> Passages
    Space --> Entities[Entities and aliases]
    Entities --> Claims[Sourced claims]
    Claims --> Passages
    Entities --> Relations[Entity relationships and content references]
    Space --> Records[Typed records and object relationships]
    Schemas[Instance-wide immutable type schemas] --> Records
    Annotations[Applicability and verification at exact revisions] -. Attach to .-> Wiki
    Annotations -. Attach to .-> Generation
```

Space selection, current membership and actual delegated scopes apply to every content operation. Schema definitions are instance-wide; their records are space-scoped. Knowledge graph traversal supplements evidence retrieval. A relationship, claim or annotation does not prove the truth of its contents.

Source/Wiki bodies use [latest-only storage](latest-only-migration.md). Expected revisions protect concurrency. Exact citations identify a content generation; retirement returns authorized `content_superseded` (410), never replacement text under the old identity. Authored quotations remain authored text and invalidated evidence is marked stale. Payload-free change feeds and retry receipts do not provide body history or rollback.

## Document ingestion

```mermaid
flowchart TB
    External[External collectors or agent research] --> Upload
    Browser[Sources file upload or replacement] --> Upload[Text ingestion or multipart REST upload]
    Upload --> Stage[Validate input and stage replacement]
    Editor[Editor in the selected space] --> PublicPreview[Core public-source preview]
    Editor --> DrivePreview[Connected Drive folder preview]
    PublicPreview --> Sample[Review samples]
    DrivePreview --> Sample
    Grant[Enabled definition and current background grant] --> Worker[Automatic source worker]
    Worker --> Public[Core website or GitHub collector]
    Public --> Stage
    Worker --> Drive[Trusted Google Drive adapter]
    Drive --> Parse[Parse changed files]
    Parse --> Recheck[Recheck Drive access and file versions]
    Recheck --> DriveStage[Stage prepared files]
    DriveStage --> Publish
    Stage --> Normal[Ordinary registered extraction job]
    Stage -. Explicit opt-in handoff .-> Queue[Leased extraction units]
    Queue --> Units[Bounded isolated parsers and selective retry]
    Units -. Enabled PDF scan handling .-> OCR[Local OCR]
    OCR --> Assemble
    Units --> Assemble[Assemble and validate complete document]
    Normal --> Assemble
    Assemble --> Publish[Atomic publication per document]
    Publish --> Current[Current published text and any retained original]
    Publish --> Index[Lexical indexes and exact passages]
    Index -. If configured .-> Vectors[Background embedding index]
    Publish --> Retire[Retire superseded bodies and derivatives]
```

[External collectors](../samples/ingestion/README.md) fetch material on their
own hosts and submit it through C0's ingestion interfaces. TXT, Markdown,
PDF and DOCX uploads use bounded extraction. For file uploads, original
retention after publication is opt-in. A URL in submission metadata does not
trigger a fetch.

For [automatic sources](automatic-sources.md), an Editor can preview a validated
public website or GitHub selection. The Core collector makes bounded network
requests and returns sample metadata. The trusted Drive adapter uses the
connected account to sample the selected folder and report which items can
be imported or skipped. C0 pairs that sample with a short-lived proof for
saving the definition. Both previews stop at review, before any document
publication.

For scheduled updates, the worker checks the enabled definition and its
background grant. Public website and GitHub collections stage documents for
extraction. Selecting website PDF attachments also retains those originals
on publication. Those attachments can use the enabled page queue through
an explicit opt-in on the definition.

The Drive adapter fetches files from the connected account's selected folder.
The worker parses changed files before staging, rechecks remote access and
file versions through the adapter, then stages and publishes the prepared
documents directly under current C0 authority. Drive indexes extractable text
and automatically retains the original PDF when a mixed PDF has textless
pages, including image-only pages. Authorized readers can open the original
to see the omitted pages.

Readers keep the last published generation while a replacement is staged.
Each new generation becomes current after successful publication.

Ordinary extraction remains the default for uploads and public sources.
The native `extraction.enabled` setting enables processing of explicitly
handed-off units. The bounded worker pool and current-owned reuse apply to
that path. The separate `ocr_enabled` setting opts in to local Tesseract on
eligible PDF scan pages. [The rollout guide](ingestion-pipeline/ROLLOUT.md)
describes supported recovery and deployment gates.

In the ordinary extraction job, a handled parser error marks processing failed
and requires explicit retry. Unexpected deterministic job failures can use
bounded job backoff. Queued units preserve successful work for selective recovery.
Inspect the actual extraction state because job success can mean the handler
recorded a parsing failure. Complete-document hashes, part membership and exact
offsets must validate before publication. See [full-document contracts](full-documents.md).

## Retrieval

```mermaid
flowchart TB
    Agent[Agent query or browser search] --> Auth[Validate account, selected space and actual scopes]
    Auth --> Current[Select current eligible source and Wiki content]
    Current --> Text[Document BM25 lexical candidates]
    Current -. Configured and ready index .-> Semantic[Query embedding and vector candidates]
    Text --> Rank[Text, semantic or hybrid document ranking]
    Semantic --> Rank
    Rank -. Optional .-> Score[Relevance rerank or threshold filter]
    Rank --> Final
    Score --> Final[Recheck access and content generation]
    Final --> Result[Bounded hits, exact references and retrieval metadata]
    Result --> Read[Agent reads full documents, sections and citations]
    Read --> Answer[External synthesis and cited answer]
```

`knowledge_search` supports `auto`, `text`, `semantic` and `hybrid`. With configured embeddings, auto requests hybrid; otherwise it uses text. English/Italian normalization and document BM25 rank ordinary queries. Explicit query syntax and [structured applicability filters](reference.md) retain exact constraints. Source search keeps its citation-list contract; optional ranker metadata does not change evidence identity.

The [retrieval evidence producer](retrieval-evidence.md) adds search-specific
whitespace normalization and one exact supporting passage to hybrid hits. Its
opt-in contextual embedding format uses recorded labels and original ancestor
headings; these prefixes are derivatives and never replace citation text.

Provider absence/failure reports fallback and leaves ordinary text ranking available. Optional scoring uses bounded candidate excerpts and can rerank or filter when configured; filtering can return no hits. It does not establish factual verification. Current authority is checked before optional I/O and again before returning results. An optional bounded graph expansion can add connected context. See [retrieval options and measurements](retrieval-benchmark.md).

Retrieval does not queue a compiler job, revise Wiki pages or execute model reasoning in C0. [Optional agent-side post-answer feedback](llm-wiki.md#what-happens-after-a-search) is a separate write workflow.

## External maintenance

A research project adds protected-space scope, managed records, leases, budgets and reports. An ordinary Wiki needs none of that project setup. The separate compiler coordinates source-backed proposals and publication under an explicit selected-space policy. Both rely on an external agent for analysis and on an external host for recurring execution.

The app consumer selects an immutable released Core through `app/pyproject.toml` and `app/uv.lock`. The producer package can contain newer capabilities; current tool discovery determines what the installed server exposes. See [development](development.md) and the [November 2026 review inventory](documentation-review.md) for historical context. Check the [baseline record](../PLAN.md#current-baseline) for the audited release and installation.
