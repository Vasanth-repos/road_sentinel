# Architecture

The approved target flow is authorized source -> local quality/perception processing -> minimized road-level event -> authenticated FastAPI ingestion -> safety assurance -> regional feed -> local client or authorized dashboard.

Milestone 1 implements only the FastAPI/Pydantic boundary, safety validation, in-memory repository, and advisory read path. It runs on loopback and uses synthetic fixtures. No raw video, GPS history, or public alert channel exists.

Unknown coverage is not safe coverage. Expiry suppresses an advisory and is not resolution. Dynamic warnings fail closed when evidence, timing, direction, coverage, or source health is uncertain.
