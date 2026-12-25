# HR Assistant: Architecture and Diagrams

## 1. Use cases

```mermaid
flowchart LR
    E([Employee])
    A([Developer / Admin])
    subgraph S[HR Assistant]
        U1(Ask about a policy)
        U2(Check leave balance)
        U3(Request leave)
        U4(Open an HR ticket)
        U5(Book an HR meeting)
        U6(Speak instead of typing)
        U7(Confirm or cancel)
        U8(Index policy documents)
    end
    E --- U1 & U2 & U3 & U4 & U5 & U6
    U3 & U4 & U5 -. include .-> U7
    A --- U8
```

## 2. System architecture

```mermaid
flowchart LR
    UI[React web app] -->|/api| API[FastAPI]
    API --> STT[faster-whisper]
    API --> G[Injection filter]
    G --> AG[LangGraph agent]
    AG --> T[HR tools<br/>in-memory lists]
    AG --> RAG[RAG chain]
    AG -->|intent, details| LLM[OpenRouter LLM]
    RAG -->|answer| LLM
    RAG --> VS[(Qdrant)]
    RAG --> BM[BM25 index]
```

## 3. Agent workflow

```mermaid
flowchart TD
    S((Start)) --> R[route]
    R -->|question| Q[question: RAG answer]
    R -->|balance| B[balance]
    R -->|leave| L[leave]
    R -->|ticket| T[ticket]
    R -->|meeting| M[meeting]
    L & T & M -->|details valid| C{confirm}
    L & T & M -->|missing or rejected| X((End))
    Q & B & C --> X
```

## 4. Sequence: policy question

```mermaid
sequenceDiagram
    actor E as Employee
    participant UI as React
    participant API as FastAPI
    participant AG as Agent
    participant RAG
    participant DB as Qdrant + BM25
    participant LLM
    E->>UI: Ask a question
    UI->>API: POST /chat
    API->>API: Check for prompt injection
    API->>AG: invoke(message)
    AG->>LLM: Classify intent
    LLM-->>AG: question
    AG->>RAG: ask(question)
    RAG->>DB: Hybrid search
    DB-->>RAG: Ranked chunks
    RAG->>RAG: Remove duplicates and unsafe chunks
    RAG->>LLM: Question + context
    LLM-->>RAG: Answer with citations
    RAG-->>AG: Answer and sources
    AG-->>API: reply
    API-->>UI: JSON
    UI-->>E: Show the answer
```

## 5. Sequence: action with confirmation

```mermaid
sequenceDiagram
    actor E as Employee
    participant UI as React
    participant API as FastAPI
    participant AG as Agent
    participant LLM
    participant T as HR tools
    E->>UI: "3 days of leave from 10 January"
    UI->>API: POST /chat
    API->>API: Check for prompt injection
    API->>AG: invoke(message)
    AG->>LLM: Classify intent
    LLM-->>AG: leave
    AG->>LLM: Extract start and days
    LLM-->>AG: JSON
    AG->>T: check_leave
    alt Missing or not allowed
        AG-->>API: Reason
        API-->>UI: Show the reason
    else Allowed
        AG-->>API: interrupt (waits)
        API-->>UI: needs_confirmation + thread_id
        E->>UI: Confirm or Cancel
        UI->>API: POST /confirm
        API->>AG: resume(decision)
        alt yes
            AG->>T: check_leave again
            alt Still allowed
                AG->>T: request_leave
                AG-->>API: Request number
            else No longer allowed
                AG-->>API: Reason
            end
        else no
            AG-->>API: Cancelled
        end
        API-->>UI: Result
    end
```

Tickets and meetings follow the same pattern. Tickets have no rule check.

## 6. Sequence: voice

```mermaid
sequenceDiagram
    actor E as Employee
    participant UI as React
    participant API as FastAPI
    participant W as faster-whisper
    E->>UI: Record
    UI->>API: POST /voice
    API->>W: transcribe
    W-->>API: Text
    API->>API: Same steps as /chat
    API-->>UI: transcript + reply
    UI-->>E: Show and read aloud
```

## 7. Sequence: indexing

```mermaid
sequenceDiagram
    actor A as Developer
    participant I as indexer
    participant P as Load, clean, chunk
    participant M as paraphrase-multilingual-MiniLM-L12-v2
    participant Q as Qdrant
    A->>I: python -m app.ingestion.indexer
    I->>P: build_chunks()
    P-->>I: Chunks
    I->>M: Embed chunks
    M-->>I: Vectors
    I->>Q: Recreate collection and store
    I-->>A: Indexed N chunks
```

## Current limits
- Requests, tickets, meetings and conversation state are kept in memory.
- No notification is sent to a manager.
- Each `/chat` call starts a new conversation.
