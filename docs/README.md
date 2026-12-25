# Repository guide

Start with the [project overview](../README.md) for the demo and the [project description](../PROJECT_DESCRIPTION.md) for its scope.

| Work area | Where files belong |
| --- | --- |
| Backend and storage | [road_sentinel](../road_sentinel/) contains API, safety rules, authorization and storage code. [migrations](../migrations/) owns schema changes. |
| Interfaces | [dashboard](../dashboard/) contains the authority console. [mobile_app](../mobile_app/) contains the Android app. |
| Detection and feedback | [ai_engine](../ai_engine/) processes detections. [signboard](../signboard/) contains the roadside feedback simulator. |
| Data and provenance | [data](../data/) contains regional inputs. [models](../models/) holds model metadata. [third_party](../third_party/) holds upstream materials and licenses. |
| Setup | [config](../config/) holds shareable configuration examples. [scripts](../scripts/) contains development commands. The launcher, dependencies and Compose files live at the root. |
| Verification | [tests](../tests/) contains Python regressions. Dashboard and Android tests live with their apps. [benchmarks](../benchmarks/) holds performance work. |
| Evidence | [audit](../audit/) holds findings. [release](../release/) holds release evidence. |
| Research and planning | [research](../research/) holds investigations, [references](../references/) source material, [business](../business/) commercial planning and [collaboration](../collaboration/) stakeholder work. |

## Engineering documents

- **Design** — [Backend](BACKEND_ARCHITECTURE.md), [database](DATABASE_ARCHITECTURE.md), [Android](MOBILE_ARCHITECTURE.md), [decisions](DECISIONS.md).
- **Security** — [Threat model](THREAT_MODEL.md), [security controls and review steps](SECURITY.md), [authentication](AUTHENTICATION_AND_AUTHORIZATION.md), [risk register](RISK_REGISTER.md).
- **Verification** — [End-to-end results](END_TO_END_TEST_REPORT.md), [progress](PROGRESS.md), [deployment readiness](DEPLOYMENT_READINESS.md).
