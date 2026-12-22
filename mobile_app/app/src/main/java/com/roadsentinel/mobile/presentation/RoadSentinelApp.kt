package com.roadsentinel.mobile.presentation

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.size
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.painterResource
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Place
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.AlertDialog
import com.roadsentinel.mobile.R
import androidx.activity.compose.BackHandler
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import com.roadsentinel.mobile.BuildConfig
import com.roadsentinel.mobile.data.VideoDemoFeed
import kotlinx.coroutines.CancellationException
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import com.roadsentinel.mobile.domain.SimulationEngine
import kotlinx.coroutines.delay
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Shapes
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.roadsentinel.mobile.domain.Advisory
import com.roadsentinel.mobile.domain.AppState
import androidx.compose.ui.platform.LocalContext
import org.json.JSONObject
import com.roadsentinel.mobile.domain.CoverageState

private val Accent = Color(0xFF0F766E)
private val AppBackground = Color(0xFFF4F6F8)
private val Ink = Color(0xFF0F172A)
private val Muted = Color(0xFF475569)
private val AppColors = lightColorScheme(
    primary = Accent,
    onPrimary = Color.White,
    secondaryContainer = Color(0xFFECFDF5),
    onSecondaryContainer = Accent,
    secondary = Color(0xFF475569),
    background = AppBackground,
    onBackground = Ink,
    surface = Color.White,
    onSurface = Ink,
    surfaceVariant = Color(0xFFF1F5F9),
    onSurfaceVariant = Muted
)
private val AppShapes = Shapes(
    small = RoundedCornerShape(4.dp),
    medium = RoundedCornerShape(6.dp),
    large = RoundedCornerShape(8.dp)
)

@Composable
fun RoadSentinelApp(model: AppViewModel = viewModel()) {
    val state by model.state.collectAsState()
    MaterialTheme(colorScheme = AppColors, typography = Typography(), shapes = AppShapes) {
        Surface(modifier = Modifier.fillMaxSize(), color = AppBackground) {
            if (!state.onboarded) OnboardingScreen(model::completeOnboarding) else MainShell(state, model)
        }
    }
}

@Composable
private fun MainShell(state: AppState, model: AppViewModel) {
    var tab by rememberSaveable { mutableStateOf("Overview") }
    if (state.drivingMode) {
        DrivingMode(state, model::toggleDriving)
        return
    }
    BackHandler(enabled = tab != "Overview") { tab = "Overview" }
    var now by remember { mutableStateOf(System.currentTimeMillis() / 1000) }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    LaunchedEffect(lifecycle, state.advisories) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (true) {
                now = System.currentTimeMillis() / 1000
                val next = state.advisories.map { it.expiresAtEpochSeconds }.filter { it > now }.minOrNull() ?: break
                delay((next - now) * 1000)
            }
        }
    }
    val visible = state.advisories.filter {
        it.verified && it.expiresAtEpochSeconds > now && it.observedAtEpochSeconds <= now &&
            state.simulationMode == it.id.startsWith("synthetic-")
    }
    val screen = state.copy(advisories = visible)
    state.selectedAdvisory?.takeIf { it in visible }?.let { AdvisoryDetails(it, model::clearSelected) }
    Scaffold(containerColor = AppBackground, bottomBar = {
        NavigationBar(containerColor = Color.White) {
            listOf("Overview" to Icons.Default.Home, "Map" to Icons.Default.Place,
                "Alerts" to Icons.Default.Notifications, "Settings" to Icons.Default.Settings).forEach { (item, icon) ->
                NavigationBarItem(selected = tab == item, onClick = { tab = item },
                    icon = { Icon(icon, contentDescription = null) }, label = { Text(item) })
            }
        }
    }) { padding ->
        when (tab) {
            "Map" -> MapScreen(state, Modifier.padding(padding))
            "Alerts" -> AdvisoryList(screen, model, Modifier.padding(padding))
            "Settings" -> SettingsScreen(state, model, Modifier.padding(padding))
            else -> HomeScreen(screen, model, Modifier.padding(padding)) { tab = "Map" }
        }
    }
}

@Composable
private fun OnboardingScreen(onComplete: () -> Unit) {
    Column(Modifier.fillMaxSize().safeDrawingPadding().verticalScroll(rememberScrollState()).padding(24.dp), verticalArrangement = Arrangement.Center) {
        BrandMark()
        Spacer(Modifier.height(16.dp))
        Text("Road Sentinel", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold, color = Accent)
        Text("Prevent Before Impact", style = MaterialTheme.typography.titleMedium)
        Spacer(Modifier.height(20.dp))
        Text("Verified road advisories are matched locally on your device. Road Sentinel does not upload GPS history, identify vehicles, or promise that a road is safe.")
        Spacer(Modifier.height(12.dp))
        Text("Synthetic Chennai demo works without location permission. Real device location is optional and stays on this phone.")
        Spacer(Modifier.height(24.dp))
        Button(
            onClick = onComplete,
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = ButtonDefaults.buttonColors(containerColor = Accent)
        ) { Text("Continue") }
    }
}

@Composable
private fun BrandMark() {
    Image(
        painterResource(R.drawable.rs_app_icon),
        contentDescription = "Road Sentinel",
        modifier = Modifier
            .size(48.dp)
            .clip(RoundedCornerShape(12.dp))
            .background(Color.White),
    )
}

@Composable
private fun HomeScreen(state: AppState, model: AppViewModel, modifier: Modifier, openMap: () -> Unit) {
    val context = LocalContext.current
    val report = remember(context) {
        JSONObject(context.assets.open("accident-history.json").bufferedReader().use { it.readText() })
    }
    val districts = report.getJSONArray("districts")
    val totalCrashes = remember(districts) {
        (0 until districts.length()).sumOf { districts.getJSONObject(it).getInt("crashes") }
    }
    val totalDeaths = remember(districts) {
        (0 until districts.length()).sumOf { districts.getJSONObject(it).getInt("deaths") }
    }

    Column(modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        // Dashboard-style Overview Header
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                BrandMark()
                Column {
                    Text("ROAD SAFETY OPERATIONS", color = Accent, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                    Text("Overview", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold, color = Ink)
                }
            }
            Surface(
                color = if (state.simulationMode) Color(0xFFFFFBEB) else Color(0xFFECFDF5),
                shape = RoundedCornerShape(4.dp),
                border = BorderStroke(1.dp, if (state.simulationMode) Color(0xFFFDE68A) else Color(0xFFA7F3D0)),
            ) {
                Text(
                    if (state.simulationMode) "Synthetic demo" else "Online",
                    Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                    color = if (state.simulationMode) Color(0xFFB45309) else Color(0xFF047857),
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.SemiBold,
                )
            }
        }

        // Regional Hazard Map Card (matches Dashboard Overview)
        Card(
            shape = RoundedCornerShape(6.dp),
            colors = CardDefaults.cardColors(containerColor = Color.White),
            border = BorderStroke(1.dp, Color(0xFFE2E8F0)),
        ) {
            OfflineChennaiMap(Modifier.fillMaxWidth().height(210.dp))
            Row(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(
                    onClick = openMap,
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(4.dp),
                    border = BorderStroke(1.dp, Color(0xFFCBD5E1)),
                ) { Text("Expand map", color = Ink, fontWeight = FontWeight.SemiBold) }
                Button(
                    onClick = model::toggleDriving,
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(4.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Accent),
                ) { Text("Driving mode \u2192", fontWeight = FontWeight.SemiBold) }
            }
        }

        // Numerical Accident & Hazard History (matches Dashboard Overview bottom section)
        Card(
            shape = RoundedCornerShape(6.dp),
            colors = CardDefaults.cardColors(containerColor = Color.White),
            border = BorderStroke(1.dp, Color(0xFFE2E8F0)),
        ) {
            Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Column {
                    Text("Accident & Hazard History", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold, color = Ink)
                    Text("Published 4-district stats (${report.getString("districtPeriod")})", style = MaterialTheme.typography.bodySmall, color = Muted)
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    MiniStatBox("Total Crashes", "%,d".format(totalCrashes), Modifier.weight(1f))
                    MiniStatBox("Total Fatalities", "%,d".format(totalDeaths), Modifier.weight(1f))
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    MiniStatBox("Active Advisories", state.advisories.size.toString(), Modifier.weight(1f))
                    MiniStatBox("Coverage", state.coverage.state.display(), Modifier.weight(1f))
                }
                HorizontalDivider(color = Color(0xFFE2E8F0))
                (0 until districts.length()).forEach { idx ->
                    val d = districts.getJSONObject(idx)
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                        Text(d.getString("name"), fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.bodyMedium, color = Ink)
                        Text(
                            "${"%,d".format(d.getInt("crashes"))} crashes · ${d.getInt("deaths")} deaths",
                            style = MaterialTheme.typography.bodySmall,
                            color = Muted,
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun MiniStatBox(label: String, value: String, modifier: Modifier = Modifier) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(14.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        border = BorderStroke(1.dp, Color(0xFFD8E3EE)),
    ) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text(label, style = MaterialTheme.typography.labelSmall, color = Muted)
            Text(value, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.Bold, color = Accent)
        }
    }
}

@Composable
private fun MapScreen(state: AppState, modifier: Modifier = Modifier) {
    val pins = DEFAULT_CHENNAI_HAZARD_PINS
    var selectedPin by remember { mutableStateOf<MapHazardPin?>(pins.firstOrNull()) }

    Column(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text("Local safety map", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                Text("${pins.size} simulated hazards plotted on Chennai offline roads", color = Muted, style = MaterialTheme.typography.bodySmall)
            }
            Surface(color = Color(0xFFECFDF5), shape = RoundedCornerShape(4.dp)) {
                Text(state.coverage.state.display(), Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                    color = Accent, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold, maxLines = 1, softWrap = false)
            }
        }
        Card(
            Modifier.fillMaxWidth().weight(1f),
            shape = RoundedCornerShape(6.dp),
            border = BorderStroke(1.dp, Color(0xFFE2E8F0)),
        ) {
            OfflineChennaiMap(
                Modifier.fillMaxSize(),
                interactive = true,
                pins = pins,
                selectedPinCode = selectedPin?.code,
            )
        }
        Row(
            Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            pins.forEach { pin ->
                val isSelected = selectedPin?.code == pin.code
                val isHigh = pin.severity == "High"
                OutlinedButton(
                    onClick = { selectedPin = pin },
                    shape = RoundedCornerShape(4.dp),
                    border = BorderStroke(1.dp, if (isSelected) Accent else Color(0xFFCBD5E1)),
                    colors = ButtonDefaults.outlinedButtonColors(
                        containerColor = if (isSelected) Color(0xFFECFDF5) else Color.White,
                        contentColor = if (isSelected) Accent else Ink,
                    ),
                    contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp),
                ) {
                    Text("${pin.code} · ${if (isHigh) "High" else "Med"}", style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold)
                }
            }
        }
        selectedPin?.let { pin ->
            Card(
                Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(6.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = BorderStroke(1.dp, Color(0xFFE2E8F0)),
            ) {
                Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                        Text("${pin.code} · ${pin.title}", fontWeight = FontWeight.Bold, color = Ink, modifier = Modifier.weight(1f))
                        Surface(
                            color = if (pin.severity == "High") Color(0xFFFEF2F2) else Color(0xFFFFFBEB),
                            shape = RoundedCornerShape(4.dp),
                        ) {
                            Text(
                                pin.severity,
                                Modifier.padding(horizontal = 8.dp, vertical = 2.dp),
                                color = if (pin.severity == "High") Color(0xFFB91C1C) else Color(0xFFB45309),
                                style = MaterialTheme.typography.labelSmall,
                                fontWeight = FontWeight.Bold,
                            )
                        }
                    }
                    Text(pin.corridor, color = Accent, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold)
                    Text(pin.summary, color = Muted, style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}

@Composable
private fun AdvisoryList(state: AppState, model: AppViewModel, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
        CrashHistory()
        if (state.simulationMode) return@Column
        Text("Cached advisories", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(12.dp))
        if (state.advisories.isEmpty()) Text("No eligible advisory is cached. This does not indicate that roads are clear.")
        state.advisories.forEach { AdvisoryCard(it) { model.select(it) } }
    }
}

@Composable
private fun SettingsScreen(state: AppState, model: AppViewModel, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Privacy centre", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        StatusCard("Location", if (state.simulationMode) "On-device GPS in Driving Mode" else "Not active outside driving mode")
        StatusCard("Data retention", "No travel history stored")
        StatusCard("Voice", "Offline TextToSpeech (EN/TA)")
        StatusCard("Network", state.connection)
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = Color.White),
            border = BorderStroke(1.dp, Color(0xFFD8E3EE)),
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("About this prototype", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                Text("English / Tamil voice availability depends on offline device voices.", style = MaterialTheme.typography.bodySmall, color = Muted)
                HorizontalDivider(color = Color(0xFFE6EDF5))
                Text("No analytics, advertising, account requirement, or persistent travel identifier.", style = MaterialTheme.typography.bodySmall, color = Muted)
            }
        }
        OutlinedButton(
            onClick = model::clearCache,
            modifier = Modifier.fillMaxWidth().height(48.dp),
            shape = RoundedCornerShape(12.dp),
            border = BorderStroke(1.dp, Color(0xFFD8E3EE)),
        ) { Text("Clear local advisory cache", fontWeight = FontWeight.SemiBold) }
    }
}

@Composable
private fun DrivingMode(state: AppState, onExit: () -> Unit) {
    var routes by rememberSaveable { mutableStateOf(true) }
    var village by remember { mutableStateOf(false) }
    BackHandler(onBack = onExit)
    if (routes && state.simulationMode) {
        if (BuildConfig.DEBUG && village) {
            VillagePreview { village = false }
            return
        }
        Column(
            Modifier.fillMaxSize().safeDrawingPadding().padding(horizontal = 16.dp, vertical = 10.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("Driving mode", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                    Text("Live offline map · 500 m hazard alerts", style = MaterialTheme.typography.labelSmall, color = Muted)
                }
                FilledTonalButton(onClick = onExit, shape = RoundedCornerShape(10.dp)) { Text("Exit") }
            }
            RoutePreview(state, Modifier.weight(1f).fillMaxWidth())
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (BuildConfig.DEBUG) {
                    OutlinedButton(
                        onClick = { village = true },
                        modifier = Modifier.weight(1f).height(44.dp),
                        shape = RoundedCornerShape(12.dp),
                        border = BorderStroke(1.dp, Color(0xFFD8E3EE)),
                        contentPadding = PaddingValues(horizontal = 8.dp),
                    ) { Text("Village USB", style = MaterialTheme.typography.labelLarge) }
                }
                OutlinedButton(
                    onClick = { routes = false },
                    modifier = Modifier.weight(1f).height(44.dp),
                    shape = RoundedCornerShape(12.dp),
                    border = BorderStroke(1.dp, Color(0xFFD8E3EE)),
                    contentPadding = PaddingValues(horizontal = 8.dp),
                ) { Text(if (BuildConfig.DEBUG) "Video USB demo" else "500 m demo", style = MaterialTheme.typography.labelLarge) }
            }
        }
        return
    }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var videoDemo by rememberSaveable { mutableStateOf(false) }
    var videoExpiry by remember { mutableStateOf<Long?>(null) }
    var elapsed by rememberSaveable { mutableIntStateOf(0) }
    var now by remember { mutableStateOf(System.currentTimeMillis() / 1000) }
    val advisory = SimulationEngine.drivingAdvisory(state, now)
    val meters = SimulationEngine.remainingMeters(elapsed)
    LaunchedEffect(lifecycle, state, videoDemo) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (videoDemo && BuildConfig.DEBUG && state.simulationMode) {
                try {
                    while (true) {
                        videoExpiry = try {
                            VideoDemoFeed.expiry()
                        } catch (cancel: CancellationException) {
                            throw cancel
                        } catch (_: Exception) {
                            null
                        }
                        now = System.currentTimeMillis() / 1000
                        delay(1500)
                    }
                } finally {
                    videoExpiry = null
                }
            }
            now = System.currentTimeMillis() / 1000
            while (SimulationEngine.remainingMeters(elapsed) > 0 &&
                SimulationEngine.drivingAdvisory(state, now) != null) {
                delay(1000)
                now = System.currentTimeMillis() / 1000
                elapsed++
            }
        }
    }
    val active = advisory != null && meters > 0
    val accent = if (active && meters <= 100) Color(0xFFA53C12) else Color(0xFF1559CE)
    Column(Modifier.fillMaxSize().safeDrawingPadding().padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)) {
        TextButton(onClick = { routes = true }) { Text("Back to demo destinations") }
        if (BuildConfig.DEBUG && state.simulationMode) {
            OutlinedButton(onClick = { videoDemo = !videoDemo; elapsed = 0; videoExpiry = null }) {
                Text(if (videoDemo) "Switch to offline approach" else "Video demo · Connect via USB")
            }
        }
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(14.dp, Alignment.CenterVertically)) {
            Text("Anna Salai · Eastbound", style = MaterialTheme.typography.titleLarge)
            val videoAlert = videoDemo && (videoExpiry ?: 0L) > now
            Card(Modifier.fillMaxWidth().semantics { liveRegion = LiveRegionMode.Polite }, colors = CardDefaults.cardColors(
                containerColor = if (videoAlert || (!videoDemo && active)) Color(0xFFFFF2DB) else Color.White)) {
                Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    when {
                        videoDemo -> {
                            Text(when {
                                videoAlert -> "Demo alert · Stationary vehicle"
                                videoExpiry == null -> "Video feed unavailable"
                                else -> "Waiting for a verified event"
                            }, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            Text(if (videoAlert) "Operator reviewed the sample video. Simulated lane obstruction."
                                else "No current demo notification. Road conditions are unknown.")
                        }
                        meters == 0 -> {
                            Text("Demo complete", style = MaterialTheme.typography.headlineMedium)
                            Text("The simulated trip has ended. Road conditions are unknown.")
                        }
                        advisory == null -> {
                            Text("Demo paused", style = MaterialTheme.typography.headlineMedium)
                            Text("A current verified demo advisory and monitored coverage are required. Road conditions are unknown.")
                        }
                        else -> {
                            Text("$meters m", style = MaterialTheme.typography.displayLarge,
                                fontWeight = FontWeight.Bold, color = accent)
                            Text(advisory.type, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            LinearProgressIndicator(progress = { meters.toFloat() / SimulationEngine.START_METERS },
                                modifier = Modifier.fillMaxWidth().height(8.dp), color = accent)
                            Text("Simulated distance · No live warning")
                        }
                    }
                }
            }
            Text(if (videoDemo) "Sample footage · No live coverage" else "Demo coverage · ${state.coverage.state.display()}", color = Muted)
            Text("Parked preview only · No GPS or voice guidance", color = Muted)
        }
        OutlinedButton(onClick = onExit, modifier = Modifier.fillMaxWidth().height(56.dp)) {
            Text("End driving mode", color = Ink, fontWeight = FontWeight.Bold)
        }
    }
}

@Composable
private fun AdvisoryCard(advisory: Advisory, onClick: () -> Unit) {
    Card(onClick = onClick, modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF3DE))) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
            Text(advisory.type, fontWeight = FontWeight.Bold, color = Ink)
            Text(advisory.segmentId.replace("-", " "), color = Muted)
            Text("View details  \u2192", color = Accent, style = MaterialTheme.typography.labelLarge)
        }
    }
}

@Composable
private fun AdvisoryDetails(advisory: Advisory, onClose: () -> Unit) {
    AlertDialog(onDismissRequest = onClose, title = { Text(advisory.type) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(if (advisory.id.startsWith("synthetic-")) "Synthetic demo" else "Cached record")
                Text(advisory.segmentId.replace("-", " "))
                Text("Direction: ${advisory.direction}")
                Text("For review only. Road conditions are unknown.")
            }
        }, confirmButton = { TextButton(onClick = onClose) { Text("Close") } })
}

@Composable
private fun StatusCard(label: String, value: String) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(14.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        border = BorderStroke(1.dp, Color(0xFFD8E3EE)),
    ) {
        Row(
            Modifier.fillMaxWidth().padding(14.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(label, fontWeight = FontWeight.Bold)
            Text(value, color = Accent, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
        }
    }
}

private fun CoverageState.display() = when (this) { CoverageState.MONITORED -> "Monitored"; CoverageState.LIMITED -> "Limited coverage"; CoverageState.UNKNOWN -> "Unknown coverage"; CoverageState.UNAVAILABLE -> "Source unavailable" }
