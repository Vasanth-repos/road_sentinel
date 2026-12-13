# Privacy audit

Checked code contracts and tests for raw video export, vehicle identity, plate/face fields, persistent tracking IDs, individual speed upload and Android GPS upload. The synthetic E2E runner explicitly reports all three prohibited transfers false. AI track state is bounded/local; signboard API accepts outcome counts only; dashboard exposes road-level records.

Residual risks: IP/request timing, local logs, in-memory prototype storage, third-party package supply chain, future map resources and deployment misconfiguration. Complete anonymity is not claimed.
