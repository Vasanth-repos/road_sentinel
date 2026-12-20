package com.roadsentinel.mobile.presentation

import android.Manifest
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import com.roadsentinel.mobile.domain.*
import com.roadsentinel.mobile.location.LocationSession
import com.roadsentinel.mobile.voice.VoiceAdvisoryEngine
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.json.JSONArray

internal fun Canvas.drawRoute(route: DemoRoute, progress: Int, dx: Float, dy: Float, scale: Float, density: Float, showDemo: Boolean) {
    val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    val path = Path()
    fun x(p: RoutePoint) = dx + p.x * scale
    fun y(p: RoutePoint) = dy + p.y * scale
    route.points.forEachIndexed { i, p ->
        if (i == 0) path.moveTo(x(p), y(p)) else path.lineTo(x(p), y(p))
    }
    paint.style = Paint.Style.STROKE
    paint.strokeJoin = Paint.Join.ROUND
    paint.strokeWidth = 8 * density
    paint.color = android.graphics.Color.WHITE
    drawPath(path, paint)
    paint.strokeWidth = 5 * density
    paint.color = 0xff145bd7.toInt()
    drawPath(path, paint)
    paint.style = Paint.Style.FILL
    paint.textSize = 12 * density
    paint.isFakeBoldText = true
    paint.textAlign = Paint.Align.CENTER
    fun pin(point: RoutePoint, color: Int, label: String, radius: Float) {
        paint.color = android.graphics.Color.WHITE
        drawCircle(x(point), y(point), (radius + 2) * density, paint)
        paint.color = color
        drawCircle(x(point), y(point), radius * density, paint)
        paint.color = android.graphics.Color.WHITE
        drawText(label, x(point), y(point) + 4 * density, paint)
    }
    pin(route.points.first(), 0xff0a7f5a.toInt(), "A", 11f)
    pin(route.points.last(), 0xff1559ce.toInt(), "B", 11f)
    if (showDemo) route.upcoming(progress).forEach {
        pin(route.position(it.meters), if (it.severity == "High") 0xffa53c12.toInt() else 0xffb86b00.toInt(), it.number.toString(), 10f)
    }
    pin(route.position(progress), 0xff145bd7.toInt(), "", 7f)
}

@Composable
internal fun RoutePreview(state: AppState, modifier: Modifier) {
    val context = LocalContext.current.applicationContext
    val lifecycle = LocalLifecycleOwner.current.lifecycle

    // Foreground-only, on-device GPS (never uploaded).
    val locationSession = remember(context) { LocationSession(context) }
    var locationGranted by remember { mutableStateOf(locationSession.hasForegroundPermission()) }
    var userLocation by remember { mutableStateOf<DeviceLocation?>(null) }
    var locationStatus by remember { mutableStateOf(if (locationGranted) "Waiting for GPS fix…" else "Location permission needed") }
    var recenterSignal by remember { mutableIntStateOf(0) }

    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { result ->
        val granted = result[Manifest.permission.ACCESS_FINE_LOCATION] == true ||
            result[Manifest.permission.ACCESS_COARSE_LOCATION] == true
        locationGranted = granted
        if (!granted) locationStatus = "Location permission denied · Demo map only"
    }

    LaunchedEffect(Unit) {
        if (!locationGranted) {
            permissionLauncher.launch(
                arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION)
            )
        }
    }

    DisposableEffect(lifecycle, locationGranted) {
        if (locationGranted) {
            locationStatus = "Waiting for GPS fix…"
            val started = locationSession.start { fix ->
                userLocation = fix
                locationStatus = if (ChennaiMapProjection.isInsideMap(fix.latitude, fix.longitude)) {
                    "Live GPS · ±${fix.accuracyMeters.toInt()} m · On-device only"
                } else {
                    "Outside Chennai offline map bounds · On-device only"
                }
            }
            if (!started) locationStatus = "Enable device location services"
        }
        onDispose { locationSession.stop() }
    }

    // Local TTS voice alert engine.
    var voiceEnabled by rememberSaveable { mutableStateOf(true) }
    val voiceEnabledRef = rememberUpdatedState(voiceEnabled)
    val voiceEngine = remember(context) { VoiceAdvisoryEngine(context) { voiceEnabledRef.value } }
    DisposableEffect(voiceEngine) { onDispose { voiceEngine.close() } }

    val rawRoutes = produceState<List<DemoRoute>?>(null, context) {
        value = withContext(Dispatchers.Default) {
            val json = JSONArray(context.assets.open("chennai_routes.json").bufferedReader().use { it.readText() })
            List(json.length()) { i ->
                val item = json.getJSONObject(i)
                val path = item.getJSONArray("points")
                DemoRoute(item.getString("name"), List(path.length()) { j ->
                    val point = path.getJSONArray(j)
                    RoutePoint(point.getInt(0).toFloat(), point.getInt(1).toFloat(), point.getInt(2))
                })
            }
        }
    }.value

    var startPoint by rememberSaveable { mutableStateOf(DemoTripCatalog.startPoints.first()) }
    var endPoint by rememberSaveable { mutableStateOf(DemoTripCatalog.endOptionsFor(DemoTripCatalog.startPoints.first()).first()) }
    var tripStarted by rememberSaveable { mutableStateOf(false) }
    var progress by rememberSaveable { mutableIntStateOf(0) }
    var playing by rememberSaveable { mutableStateOf(false) }
    var showDemo by rememberSaveable { mutableStateOf(true) }
    var lastAlertKey by remember { mutableStateOf<String?>(null) }
    var inspectedHazard by remember { mutableStateOf<DemoObstacle?>(null) }

    val activeRoute = remember(rawRoutes, startPoint, endPoint, tripStarted) {
        if (!tripStarted || rawRoutes.isNullOrEmpty()) return@remember null
        val base = rawRoutes.find { it.name.equals(endPoint, ignoreCase = true) }
            ?: rawRoutes.find { it.name.equals(startPoint, ignoreCase = true) }
            ?: rawRoutes.first()
        DemoRoute(
            name = endPoint,
            points = base.points,
            startName = startPoint,
            customObstacles = DemoTripCatalog.hazardsFor(startPoint, endPoint, base.length),
        )
    }

    var now by remember { mutableStateOf(System.currentTimeMillis() / 1000) }
    val eligible = state.simulationMode && state.coverage.state == CoverageState.MONITORED &&
        state.coverage.updatedAtEpochSeconds in (now - 3599)..now

    LaunchedEffect(activeRoute?.startName, activeRoute?.name, playing, lifecycle, state.coverage) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (true) {
                now = System.currentTimeMillis() / 1000
                if (!state.simulationMode || state.coverage.state != CoverageState.MONITORED ||
                    state.coverage.updatedAtEpochSeconds !in (now - 3599)..now) {
                    playing = false
                    break
                }
                if (activeRoute == null) break
                delay(1000)
                if (playing) {
                    progress = minOf(activeRoute.length, progress + maxOf(10, activeRoute.length / 60))
                    if (progress == activeRoute.length) playing = false
                }
            }
        }
    }

    val upcoming = if (eligible && showDemo && activeRoute != null) activeRoute.upcoming(progress) else emptyList()
    val nextObstacle = upcoming.firstOrNull()
    val nextDistance = if (nextObstacle != null) maxOf(0, nextObstacle.meters - progress) else 0
    val inAlertWindow = nextObstacle != null && nextDistance in 1..ChennaiMapProjection.ALERT_WINDOW_METERS

    // Speak each upcoming hazard only once it is within 500 m (and again inside 150 m).
    LaunchedEffect(activeRoute?.startName, activeRoute?.name, nextObstacle?.number, inAlertWindow, nextDistance <= 150, voiceEnabled, eligible, showDemo) {
        if (!eligible || !showDemo || !voiceEnabled || !inAlertWindow || nextObstacle == null) return@LaunchedEffect
        val r = activeRoute ?: return@LaunchedEffect
        val stage = if (nextDistance <= 150) "near" else "500m"
        val key = "${r.startName}-${r.name}-${nextObstacle.number}-$stage"
        if (key != lastAlertKey) {
            val message = ChennaiMapProjection.nextHazardAnnouncement(nextObstacle, nextDistance)
            if (message != null && voiceEngine.speakVerified(message)) {
                lastAlertKey = key
            }
        }
    }

    // In-app Hazard Details modal.
    inspectedHazard?.let { hazard ->
        val dist = maxOf(0, hazard.meters - progress)
        AlertDialog(
            onDismissRequest = { inspectedHazard = null },
            title = {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Surface(
                        color = if (hazard.severity == "High") Color(0xFFFFE5CC) else Color(0xFFFFF3DE),
                        shape = RoundedCornerShape(8.dp),
                    ) {
                        Text(
                            "${hazard.severity.uppercase()} SEVERITY · ${hazard.category}",
                            Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                            color = if (hazard.severity == "High") Color(0xFF9C3211) else Color(0xFF8A4B00),
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                    Text(hazard.title, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                }
            },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("$startPoint → $endPoint · ${if (dist == 0) "Passed" else "$dist m ahead"}",
                        fontWeight = FontWeight.SemiBold, color = Color(0xFF1559CE))
                    Text(hazard.description)
                    Surface(color = Color(0xFFF3F6FB), shape = RoundedCornerShape(10.dp), modifier = Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            Text("Recommended action", style = MaterialTheme.typography.labelSmall, color = Color(0xFF51657D))
                            Text(hazard.action, fontWeight = FontWeight.SemiBold)
                        }
                    }
                    Text("Simulated demo hazard · No live road warning.", style = MaterialTheme.typography.bodySmall, color = Color(0xFF51657D))
                }
            },
            confirmButton = {
                Button(onClick = {
                    ChennaiMapProjection.nextHazardAnnouncement(hazard, maxOf(1, dist))?.let {
                        voiceEngine.speakVerified(it, nowMillis = System.currentTimeMillis() + 31_000L)
                    }
                }) { Text("Speak alert") }
            },
            dismissButton = {
                TextButton(onClick = { inspectedHazard = null }) { Text("Close") }
            },
        )
    }

    val cardBorder = BorderStroke(1.dp, Color(0xFFD8E3EE))

    Column(modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        // Immediate map with live blue location dot on top.
        Card(
            shape = RoundedCornerShape(16.dp),
            colors = CardDefaults.cardColors(containerColor = Color.White),
            border = cardBorder,
        ) {
            OfflineChennaiMap(
                modifier = Modifier.fillMaxWidth().height(if (tripStarted) 250.dp else 210.dp),
                interactive = true,
                route = activeRoute?.takeIf { eligible },
                progress = progress,
                showDemo = showDemo,
                userLocation = userLocation,
                recenterSignal = recenterSignal,
            )
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text(locationStatus, Modifier.weight(1f), style = MaterialTheme.typography.bodySmall, color = Color(0xFF365268))
                if (locationGranted) {
                    FilledTonalButton(
                        onClick = { recenterSignal++ },
                        shape = RoundedCornerShape(10.dp),
                        contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp),
                    ) { Text("My location", style = MaterialTheme.typography.labelLarge) }
                } else {
                    Button(
                        onClick = {
                            permissionLauncher.launch(
                                arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION)
                            )
                        },
                        shape = RoundedCornerShape(10.dp),
                        contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp),
                    ) { Text("Allow GPS", style = MaterialTheme.typography.labelLarge) }
                }
            }
        }

        if (!tripStarted) {
            // Start & End point picker with curated options.
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = cardBorder,
            ) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text("Plan your demo trip", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                    Text("Starting point", style = MaterialTheme.typography.labelLarge, color = Color(0xFF51657D))
                    OptionGrid(
                        options = DemoTripCatalog.startPoints,
                        selected = startPoint,
                        onSelect = { chosen ->
                            startPoint = chosen
                            if (endPoint == chosen) {
                                endPoint = DemoTripCatalog.endOptionsFor(chosen).first()
                            }
                        },
                    )
                    Text("Ending point", style = MaterialTheme.typography.labelLarge, color = Color(0xFF51657D))
                    OptionGrid(
                        options = DemoTripCatalog.endOptionsFor(startPoint),
                        selected = endPoint,
                        onSelect = { endPoint = it },
                    )
                    Button(
                        onClick = {
                            progress = 0
                            playing = true
                            showDemo = true
                            lastAlertKey = null
                            tripStarted = true
                        },
                        enabled = rawRoutes != null,
                        modifier = Modifier.fillMaxWidth().height(48.dp),
                        shape = RoundedCornerShape(12.dp),
                    ) {
                        Text(
                            if (rawRoutes == null) "Loading routes…" else "Start $startPoint → $endPoint",
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                }
            }
            Text(
                "On-device GPS stays on this phone. Demo hazards are generated for the selected route only.",
                style = MaterialTheme.typography.bodySmall,
                color = Color(0xFF51657D),
            )
            return@Column
        }

        // Voice toggle + Hazards toggle buttons.
        Row(
            Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            FilledTonalButton(
                onClick = {
                    voiceEnabled = !voiceEnabled
                    if (voiceEnabled && nextObstacle != null) lastAlertKey = null
                },
                modifier = Modifier.weight(1f).height(46.dp),
                shape = RoundedCornerShape(12.dp),
            ) { Text(if (voiceEnabled) "Voice: ON" else "Voice: MUTED", fontWeight = FontWeight.SemiBold) }
            OutlinedButton(
                onClick = { showDemo = !showDemo },
                modifier = Modifier.weight(1f).height(46.dp),
                shape = RoundedCornerShape(12.dp),
                border = cardBorder,
            ) { Text(if (showDemo) "Hide hazards" else "Show hazards", fontWeight = FontWeight.SemiBold) }
        }

        if (inAlertWindow) {
            Card(
                onClick = { inspectedHazard = nextObstacle },
                modifier = Modifier.fillMaxWidth().semantics { liveRegion = LiveRegionMode.Polite },
                shape = RoundedCornerShape(14.dp),
                colors = CardDefaults.cardColors(
                    containerColor = if (nextDistance <= 150) Color(0xFFFFE5CC) else Color(0xFFFFF3DE)
                ),
                border = BorderStroke(1.dp, if (nextDistance <= 150) Color(0xFFE08E68) else Color(0xFFF0C97A)),
            ) {
                Row(
                    Modifier.fillMaxWidth().padding(14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text(
                            "Next hazard · $nextDistance m ahead",
                            style = MaterialTheme.typography.labelLarge,
                            color = if (nextDistance <= 150) Color(0xFFA53C12) else Color(0xFF8A4B00),
                            fontWeight = FontWeight.Bold,
                        )
                        Text(nextObstacle.title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                        Text("${nextObstacle.severity} · Tap for details", style = MaterialTheme.typography.bodySmall)
                    }
                    FilledTonalButton(
                        onClick = {
                            ChennaiMapProjection.nextHazardAnnouncement(nextObstacle, nextDistance)?.let {
                                voiceEngine.speakVerified(it, nowMillis = System.currentTimeMillis() + 31_000L)
                            }
                        },
                        shape = RoundedCornerShape(10.dp),
                    ) { Text("Speak") }
                }
            }
        } else if (nextObstacle != null) {
            Card(
                onClick = { inspectedHazard = nextObstacle },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(14.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = cardBorder,
            ) {
                Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text("No hazard alert within next 500 m", fontWeight = FontWeight.Bold)
                    Text(
                        "Next simulated: ${nextObstacle.title} in $nextDistance m · Tap for details",
                        style = MaterialTheme.typography.bodySmall,
                        color = Color(0xFF51657D),
                    )
                }
            }
        } else if (!eligible) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(14.dp),
                colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF3DE)),
                border = BorderStroke(1.dp, Color(0xFFF0C97A)),
            ) { Text("Demo coverage unavailable. Road conditions are unknown.", Modifier.padding(14.dp)) }
        }

        // Active route progress card.
        if (activeRoute != null) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(14.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = cardBorder,
            ) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text("$startPoint → $endPoint", fontWeight = FontWeight.Bold)
                            Text("${activeRoute.length - progress} m remaining", style = MaterialTheme.typography.bodySmall, color = Color(0xFF51657D))
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            OutlinedButton(
                                onClick = { playing = false; tripStarted = false },
                                shape = RoundedCornerShape(10.dp),
                                contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                            ) { Text("Change") }
                            Button(
                                onClick = {
                                    if (progress == activeRoute.length) progress = 0
                                    playing = !playing
                                },
                                enabled = eligible,
                                shape = RoundedCornerShape(10.dp),
                                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp),
                            ) { Text(when { playing -> "Pause"; progress == activeRoute.length -> "Replay"; progress > 0 -> "Resume"; else -> "Start" }) }
                        }
                    }
                    LinearProgressIndicator(
                        progress = { progress.toFloat() / activeRoute.length },
                        modifier = Modifier.fillMaxWidth().height(8.dp),
                    )
                }
            }
        }

        if (!showDemo) {
            CrashHistory()
        } else if (activeRoute != null) {
            Text("Route hazards (tap for details)", style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold)
            activeRoute.obstacles.forEach { obstacle ->
                val remaining = obstacle.meters - progress
                Card(
                    onClick = { inspectedHazard = obstacle },
                    shape = RoundedCornerShape(12.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = when {
                            remaining in 1..ChennaiMapProjection.ALERT_WINDOW_METERS -> Color(0xFFFFF3DE)
                            else -> Color.White
                        }
                    ),
                    border = cardBorder,
                ) {
                    Row(Modifier.fillMaxWidth().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            Text("${obstacle.number}. ${obstacle.title}", fontWeight = FontWeight.SemiBold)
                            Text("${obstacle.category} · ${obstacle.severity}", style = MaterialTheme.typography.bodySmall, color = Color(0xFF51657D))
                        }
                        Text(
                            if (remaining <= 0) "Passed" else "$remaining m",
                            fontWeight = FontWeight.Bold,
                            color = if (remaining in 1..ChennaiMapProjection.ALERT_WINDOW_METERS) Color(0xFF9C3211) else Color(0xFF365268),
                        )
                    }
                }
            }
        }

        Text(
            "On-device GPS stays on this phone. Hazards shown are simulated for parked demo only; no live road guidance.",
            style = MaterialTheme.typography.bodySmall,
            color = Color(0xFF51657D),
        )
    }
}

@Composable
private fun OptionGrid(options: List<String>, selected: String, onSelect: (String) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        for (rowStart in options.indices step 2) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                for (offset in 0..1) {
                    val i = rowStart + offset
                    if (i < options.size) {
                        val label = options[i]
                        val active = label == selected
                        OutlinedButton(
                            onClick = { onSelect(label) },
                            modifier = Modifier.weight(1f).height(44.dp),
                            shape = RoundedCornerShape(10.dp),
                            colors = ButtonDefaults.outlinedButtonColors(
                                containerColor = if (active) Color(0xFF1559CE) else Color.White,
                                contentColor = if (active) Color.White else Color(0xFF102440),
                            ),
                            border = BorderStroke(1.dp, if (active) Color(0xFF1559CE) else Color(0xFFD8E3EE)),
                            contentPadding = PaddingValues(horizontal = 8.dp),
                        ) { Text(label, fontWeight = FontWeight.SemiBold) }
                    } else {
                        Spacer(Modifier.weight(1f))
                    }
                }
            }
        }
    }
}
