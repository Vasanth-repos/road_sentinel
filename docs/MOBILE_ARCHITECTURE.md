# Mobile architecture

`mobile_app/` is a native Kotlin/Compose prototype using MVVM, StateFlow, Room cache, Retrofit/OkHttp backend access and pure on-device relevance decisions. The backend remains the publication authority. The app has no background-location permission, analytics, advertising, account requirement or persistent travel identifier.

Layers: Compose presentation → `AppViewModel` → domain relevance/simulation → Room cache and Retrofit repository. `LocationSession` is foreground-only and stopped explicitly; `SyncScheduler` uses WorkManager with a bounded six-hour default interval. Dynamic driving mode is simulation-only until human-factors and controlled testing are approved.
