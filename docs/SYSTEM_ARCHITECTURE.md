# System architecture

```mermaid
flowchart LR
  V[Authorized recorded video] --> AI[Local AI reasoning]
  AI --> O[Road-level observation]
  O --> API[FastAPI + Safety Assurance]
  API --> DB[(Memory / PostGIS)]
  DB --> D[Authority dashboard]
  DB --> M[Android regional cache]
  S[Synthetic speed simulator] --> B[Local signboard decision]
  B --> A[Aggregate-only API]
  A --> D
```

The backend is authoritative for publication and lifecycle. Clients only consume eligible records or operate in simulation. No raw imagery, identity, GPS history or individual speed record crosses the privacy boundary.
