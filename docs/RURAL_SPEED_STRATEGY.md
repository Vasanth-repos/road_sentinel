# Road Sentinel | Safer speeds on rural roads and highways

**Product decision** — Make the approach to a village crossing the first unit of work. Give drivers anonymous roadside feedback before the crossing, then show the authority whether approach speeds changed and which physical defects still need attention. A driver should benefit without a phone, account or mobile signal.

This is a design and evaluation plan. Current approval covers simulation only. No road, sign placement, speed limit, camera or intervention has been approved for public use.

## 1. What the theme measures

India recorded 487,707 crashes and 177,175 fatalities in 2024. [MoRTH, Road Accidents in India 2024](https://morth.gov.in/backend/documents/uploaded/Road%20Accidents%20in%20India%20-%202024.pdf), Tables 2.1, 3.1 and 7.1, reports the following.

| Classification | Recorded crashes | Recorded fatalities |
| --- | ---: | ---: |
| Rural location | 304,090 (62.4%) | 125,422 (70.8%) |
| National Highways including expressways | 150,958 (31.0%) | 64,772 (36.6%) |
| Over-speeding recorded | 345,024 (70.74%) | 124,522 (70.28%) |

These are overlapping national categories. Their intersection cannot be inferred from the totals. They do not estimate the chance of a crash per journey, prove a single cause, or predict the benefit of this product. The crash percentage uses the table counts, which differ from the nearby chart. Obtain local traffic volumes, road geometry, injury records and site observations before ranking individual approaches.

## 2. Essential capabilities and current limitations

| Priority | Need | Evidence in this project | Required upgrade |
| --- | --- | --- | --- |
| P0 | Protect people without smartphones, including riders and pedestrians | Android demo and browser signboard only | Roadside feedback that runs locally. Keep physical signs in place and the phone optional. |
| P0 | Recognize a speed transition before the conflict | Chennai routes start at one fixed point. Stops occur at 20%, 50% and 80% of every simulated journey | Use surveyed positions along a directional road segment, including the start of the applicable limit, crossings and junctions. Test both approaches and parallel roads. |
| P0 | Trust the posted limit | Python checks verification and dates. Browser accepts a numeric limit and has its own decision function | One decision engine. Bind every limit to its authority, sign location, effective range, direction, vehicle applicability and revision. Suppress numerical feedback if ambiguous. |
| P0 | Trust the speed reading | Only synthetic measurements. YOLOX and ByteTrack track objects in images | Use calibrated radar against a reference instrument in controlled testing. Test motorcycles, buses, tractors, queues, opposing traffic and vehicles side by side. Never convert uncalibrated pixels directly to km/h. |
| P0 | Prevent a misleading display | Measurement uncertainty and multi-target checks exist. The Python age comparison alone accepts future timestamps. Browser and Python fallback logic differ | Reject invalid clocks, wrong sites, stale samples and untrusted limits. Require one reliable approaching target for individual feedback. Test that a previous warning clears. |
| P0 | Work at night and during failures | No physical brightness, glare, rain, power or readability evidence | Audit signs, markings, reflectors, vegetation and sight distance after dark. Test dimming, battery, clock drift, watchdog blanking, power recovery and network loss. A working radar does not prove sign visibility. |
| P1 | Warn about a hazard beyond a bend or crest | Local video replay has human review. No validated rural CCTV pipeline or guaranteed warning lead time | Keep obstruction review separate from speed feedback. Match events by approach and expiry. Measure sensing, review and display delay. Suppress late or uncertain messages. |
| P1 | Fix the road itself | Authority queue and maintenance tasks exist | Add a site inspection form, owner, due date, before/after records and independent reinspection. Keep unresolved hazards open after expiry. |
| P1 | Support low-cost enforcement planning | Anonymous aggregate counts only | Show staffed review windows by site and time with sample sizes and sensor uptime. No fines, plates, driver histories or proof of individual violations. |
| P1 | Show measurable benefit | Simulations and software tests only | Measure speeds near the crossing, including after drivers pass the board. Compare equivalent traffic periods and a comparison site. |
| P2 | Expand beyond one approach | Offline map geometry lacks validated turn restrictions and lane direction | Add approved road inventories for rural curves, work zones, school access, bus stops, median openings and slow farm traffic. Validate each setting separately. |

P0 means required for a credible speed demonstration. P1 supports a controlled study. P2 follows evidence from that study. Cost, permits, theft protection, local maintenance, language comprehension and independent safety review remain deployment constraints.

Code reviewed includes [route simulation](../mobile_app/app/src/main/java/com/roadsentinel/mobile/domain/DemoRoute.kt), [browser simulator](../dashboard/src/signboardDecision.ts), [compliance checks](../signboard/compliance.py), [board decisions](../signboard/decision.py), [video review](../road_sentinel/video_demo.py) and [deployment readiness](DEPLOYMENT_READINESS.md).

## 3. The differentiating experiment

**Do drivers slow down at the crossing, or only beside the sign?**

Choose a synthetic village entrance with a side road, bus stop and poorly visible crossing. Model one direction at a time. Show the approach on one dashboard timeline.

1. **A — upstream.** Measure the incoming speed distribution and traffic volume before the feedback area.
2. **B — feedback.** A local controller compares a fresh speed interval with the limit applicable at the measurement point. A lower limit ahead is not yet enforceable here. A separate advance notice requires approved wording and placement.
3. **C — crossing approach.** An independent counter measures the distribution near the conflict. Compare time buckets, never match vehicles between sensors. Flag intervening turns and traffic composition changes that could distort comparisons.
4. **Authority follow-up.** If speeds stay high near C or the night inspection fails, create a review task for the road engineer. Inspect gateway design, markings, crossing visibility, lighting and junction geometry. A work order closes only after inspection and repeat measurement.

Start with two simulated counters. A lower-cost study can rotate one calibrated instrument between matched periods, with weaker evidence explicitly flagged. A second independent sensor enables simultaneous measurement. Do not call either arrangement affordable until costs are quoted.

## 4. Demonstration script and acceptance checks

Use one simulated corridor ID, one direction, one clock and one event log across the website and Android preview. Label every screen as synthetic. Keep the current mobile obstacle sequence as a separate tutorial. The proposed corridor replay must use the same event positions and expiry on both screens.

| Scene | Synthetic input | Expected visible behaviour |
| --- | --- | --- |
| Village entry | 68 ± 2 km/h, verified applicable limit 50, one approaching target | Board shows SLOW DOWN. Dashboard shows why. No identity stored. |
| Borderline | 51 ± 3 against 50 | No speeding claim. Interval overlaps the limit. |
| Mixed traffic | Two motorcycles and a bus overlap | No individual speed shown. Only an approved generic message if valid. |
| Wrong approach | Vehicle leaving the village or on a parallel service road | No targeted feedback or phone warning. |
| Sign missing | Conflicting speed records, expired configuration or wrong vehicle class | Suppress disputed number. Open an authority verification task. |
| Night failure | Poor video quality or glare | Suppress unsupported AI claims. Record visibility inspection. Independent valid speed sensing remains separate. |
| Network outage | Valid local configuration, then expired configuration | Continue only locally authorized functions. Blank unsupported dynamic output when validity lapses. |
| Power recovery | Reboot with stale warning or clock set incorrectly | No old message replay. Require current health and time. |
| Obstruction | Reviewed truck event ahead, then passed, opposite direction or expired | Only the relevant active demo event appears. Expiry never means road clear. |
| Weak intervention | Simulated speeds fall by the board but remain high at the crossing | Dashboard reports limited evidence of benefit and requests engineering review. |

All numbers above are test fixtures. Actual limits, advance placement, visibility distances and message designs require local approval. For a timing illustration only, at 80 km/h a vehicle travels about 178 m in eight seconds before review or delivery. A detector that waits eight seconds cannot guarantee advance warning. A qualified engineer must assess sight distance, reaction, grade, surface, vehicle mix and end-to-end delay.

## 5. Delivery sequence

| Order | Deliverable | Exit evidence |
| --- | --- | --- |
| 1 | One shared decision service and versioned synthetic corridor file | Browser and Python agree on all scripted cases. Android sees only eligible demo metadata. |
| 2 | Synchronized map, board, approach speeds, degraded mode and task creation | Replay works without internet. A wrong-direction or expired event disappears. No unsupported live claims. |
| 3 | Instrument and display bench tests after approval | Reference error distribution, target ambiguity, actual message duration, power consumption, day/night readability and recovery logs. |
| 4 | Permissioned shadow study with displays disabled | Site survey, calibration, privacy review, signed permissions and independent go/no-go. |
| 5 | Separately approved controlled intervention | Matched comparison results, costs, safety incidents and documented decision to revise, stop or expand. |

## 6. Evidence for a decision

- **Primary outcome** — change in the 85th-percentile approach speed at C. Calculate the before/after change at the intervention site minus the same change at a matched comparison site. Report uncertainty using comparable days as sampling units.
- **Supporting outcomes** — median speed, confidently above-limit share, uncertain share, traffic volume, vehicle mix, uptime and missing periods by direction, day/night and weather. Report valid observations, exclusions and reasons separately. Never count missing data as compliant traffic.
- **Safety checks** — incorrect target displays, wrong limits, late alerts, stale messages, visibility failures, abrupt braking observations and diversion to side roads. Any misleading display triggers suspension and review. Never withhold existing mandated treatments for an experiment.
- **Privacy** — compute histograms locally. Reject identifiers and raw footage. Suppress small cells under an approved policy. Store only site, direction, time bucket, counts, quality and configuration version. Keep maintenance and audit records separately.
- **Cost** — compare passive markings and signs alone, feedback plus a portable reference instrument, and simultaneous measurement. Include civil works, display, radar, battery, solar, calibration, cleaning, vandalism, downtime and servicing. Report annual cost per monitored approach and per valid monitoring hour.
- **Claims** — predefine minimum useful change and study duration with the authority. Publish negative results. A speed change is an intermediate outcome. Injury reduction requires a separate longer-term evaluation with exposure and comparison data.

This approach follows the [WHO speed management manual](https://www.who.int/publications/m/item/speed-management--a-road-safety-manual-for-decision-makers-and-practitioners.-2nd-edition/), [MoRTH's description of engineering treatments](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2110971) and [FHWA rural countermeasure guidance](https://highways.dot.gov/safety/local-rural/speed-management-manual-local-rural-road-owners/3-identifying-countermeasures). The latter is comparative guidance. Indian road authorities determine applicable requirements.
