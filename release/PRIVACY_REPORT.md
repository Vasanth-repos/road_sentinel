# Privacy report

Static review and existing regression tests preserve the approved restrictions: no personal GPS upload/history, ANPR, facial recognition, persistent vehicle identity, cross-camera tracking, raw CCTV export or individual speed history.

Temporary track IDs remain camera-local. Synthetic data is labelled separately. Privacy status is **partially verified** because production backups, device runtime and deployed infrastructure are not in scope or available. Any confirmed privacy violation is release-blocking.
