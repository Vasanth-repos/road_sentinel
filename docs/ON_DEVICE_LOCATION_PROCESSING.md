# On-device location processing

The manifest requests only coarse/fine foreground location permissions. No background permission is declared. `LocationSession` uses a passive provider while the explicit session is active and removes updates on stop. `DeviceLocation` is an in-memory domain value used for relevance decisions; the app does not persist or upload coordinates, routes, speed history or movement history.
