# CORS and CSRF test report

- Approved local origins receive CORS permission.
- Unapproved origins do not receive `Access-Control-Allow-Origin`.
- Wildcard origins are rejected by configuration.
- Credentialed browser CORS is disabled.
- The dashboard uses authorization headers rather than cookie sessions; cookie-CSRF protection is therefore not claimed.
