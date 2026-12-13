# 60 potential risks (historical stress test, not observed bugs)
1 rural coverage; 2 CCTV access; 3 camera quality; 4 Indian crash data; 5 outdated maps; 6 missing exposure.
7 false positives; 8 false negatives; 9 poor visibility; 10 occlusion; 11 domain shift; 12 confidence calibration; 13 track switches; 14 speed accuracy.
15 stopped vehicle context; 16 temporary diversions; 17 legitimate lane changes; 18 authorized vending/parking; 19 pedestrian unpredictability; 20 blind curve sensing; 21 pothole severity; 22 flood passability; 23 animal unpredictability; 24 cones not proof of closure.
25 adoption; 26 battery; 27 background OS; 28 connectivity; 29 inaudible voice; 30 alert fatigue; 31 panic braking; 32 overdependence.
33 GPS error; 34 parallel roads; 35 latency; 36 stale hazards; 37 moving hazards.
38 arbitrary risk weights; 39 count bias; 40 unknown treated safe; 41 risk displacement; 42 historical staleness; 43 near-miss proxy validity.
44 fake reports; 45 coordinated reports; 46 sensor inconsistency; 47 duplicates (44–46 largely avoided by rejecting crowdsourcing and user sensing).
48 GPS privacy; 49 faces/plates; 50 cyber spoofing; 51 unauthorized enforcement; 52 liability.
53 bandwidth; 54 compute; 55 maintenance; 56 funding; 57 jurisdiction; 58 no authority action; 59 verifier workload; 60 scope creep.
Mitigation baseline: authorized sources, coverage labels, calibrated site-specific validation, local processing, no personal uploads, authenticated ingestion, expiry, direction matching, fail-safe suppression, short non-directive warnings, independent testing, staged rollout. Do not assume all risks solved. Record each risk's status and evidence before enabling related features.
