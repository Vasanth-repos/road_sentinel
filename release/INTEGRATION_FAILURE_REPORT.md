# Integration failure report

Resolved during Stage 16.3:

- Persistent repository readiness was previously reported without a database probe; `/ready` now fails closed when configured storage is unavailable.
- Persisted reads discarded the Safety Assurance decision; repository reads now reconstruct the persisted decision.
- Repository parent/child insert ordering and session handling were fixed in Stage 16.1.

Remaining failures/blocks: durable dashboard maintenance state, region-scoped authorization, full AI publisher, approved real media/licensing, mobile runtime and main-database migration adoption.
