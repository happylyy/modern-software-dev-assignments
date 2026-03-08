```mermaid
flowchart LR
    U[User Browser] --> A[FastAPI App]
    A --> F[Frontend Page]

    F -->|extract| R1[action_items Router]
    F -->|mark done| R1
    F -->|list items| R1

    F -->|create note| R2[notes Router]
    F -->|get note| R2

    R1 --> S[Extraction Service]
    S --> O[Ollama Runtime]

    R1 --> D[DB Layer]
    R2 --> D

    D --> DB[(SQLite)]

    T[Test Suite] -.-> S
```

- FastAPI App: `week2/app/main.py`
- Frontend Page: `week2/frontend/index.html`
- notes Router: `week2/app/routers/notes.py`
- DB Layer: `week2/app/db.py`
- action_items Router: `week2/app/routers/action_items.py`
- Extraction Service: `week2/app/services/extract.py`


