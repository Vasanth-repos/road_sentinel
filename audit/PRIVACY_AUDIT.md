# Privacy audit

Core hazard models exclude faces, registration numbers, driver identity, personal GPS history and persistent cross-camera IDs. Tracking IDs are temporary and camera-local. Speed analytics accept aggregates only. Mobile documentation describes foreground/local handling and no background location.

Residual risks: local model/video processing, Android Room cache, logs, dashboard browser state, generated APK and future PostGIS retention need a tested retention/deletion policy. Privacy claims are prototype design controls, not an independent privacy assessment. Raw footage must remain local and access-controlled in any future pilot.

