# Authentication and authorization

Local synthetic mode uses environment-provided source/admin tokens and explicit role headers for prototype testing. Token comparison is constant-time. Non-synthetic mode rejects placeholder credentials.

This is not a production identity system: password login, refresh sessions, rotation, revocation, region assignment and machine-signed requests are not implemented.
