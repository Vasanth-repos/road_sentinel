# Prototype privacy impact assessment

| Data | Purpose | Retention/access | Mitigation | Status |
|---|---|---|---|---|
| Road-level hazard metadata | Safety review | In-memory prototype; authorized roles | strict schema, no identity fields | software verified |
| Temporary camera-local track ID | Frame-local reasoning | not exported | no persistent/cross-camera tracking | software design |
| Mobile location | local relevance | device-only bounded cache | no GPS upload/history | prototype design |
| Speed feedback | anonymous aggregate | counts only | no individual measurement storage | software verified |
| Audit metadata | accountability | in-memory prototype | role protection, no credentials | partial |

Controller/processor roles, notices, rights, lawful basis, deletion periods and incident obligations require qualified review. This is not a claim of complete anonymity or legal compliance.
