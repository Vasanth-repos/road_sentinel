package com.roadsentinel.mobile.presentation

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
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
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
import com.roadsentinel.mobile.domain.CoverageState

private val Accent = Color(0xFF1559CE)
private val AppBackground = Color(0xFFF3F6FB)
private val Ink = Color(0xFF102440)
private val Muted = Color(0xFF51657D)
private val AppColors = lightColorScheme(
    primary = Accent,
    onPrimary = Color.White,
    secondaryContainer = Color(0xFFE0ECFF),
    onSecondaryContainer = Accent,
    secondary = Color(0xFF4D6870),
    background = AppBackground,
    onBackground = Ink,
    surface = Color.White,
    onSurface = Ink,
    surfaceVariant = Color(0xFFEAF0F1),
    onSurfaceVariant = Muted
)
private val AppShapes = Shapes(
    small = RoundedCornerShape(12.dp),
    medium = RoundedCornerShape(16.dp),
    large = RoundedCornerShape(22.dp)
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
    var tab by rememberSaveable { mutableStateOf("Home") }
    if (state.drivingMode) {
        DrivingMode(state, model::toggleDriving)
        return
    }
    BackHandler(enabled = tab != "Home") { tab = "Home" }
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
            listOf("Home" to Icons.Default.Home, "Map" to Icons.Default.Place,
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
    Image(painterResource(R.drawable.rs_mark), null, Modifier.size(46.dp).clip(RoundedCornerShape(13.dp)))
}

@Composable
private fun HomeScreen(state: AppState, model: AppViewModel, modifier: Modifier, openMap: () -> Unit) {
    Column(modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            BrandMark()
            Column {
                Text("Road Sentinel", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                Text(if (state.simulationMode) "CHENNAI  /  SYNTHETIC DEMO" else "CHENNAI  /  OFFLINE",
                    color = Accent, style = MaterialTheme.typography.labelMedium)
            }
        }
        Spacer(Modifier.height(18.dp))
        Card(onClick = openMap, colors = CardDefaults.cardColors(containerColor = Color.White)) {
            OfflineChennaiMap(Modifier.fillMaxWidth().height(184.dp))
            Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("Chennai roads", fontWeight = FontWeight.Bold)
                    Text("Offline map", color = Muted, style = MaterialTheme.typography.bodySmall)
                }
                Text("Open map  \u2192", color = Accent, fontWeight = FontWeight.SemiBold)
            }
        }
        Spacer(Modifier.height(16.dp))
        if (state.simulationMode) {
            Card(colors = CardDefaults.cardColors(containerColor = Ink)) {
                Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text("Driving mode", color = Color.White, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                    Text("Preview while parked. Simulated trip only, no GPS or live guidance.", color = Color(0xFFCEE0F9),
                        style = MaterialTheme.typography.bodyMedium)
                    Button(onClick = model::toggleDriving, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(12.dp)) {
                        Text("Start driving demo")
                    }
                }
            }
        }
        CrashHistory()
        if (!state.simulationMode) state.advisories.forEach { AdvisoryCard(it) { model.select(it) } }
        Spacer(Modifier.height(12.dp))
        StatusCard("Connection", state.connection)
        StatusCard("Coverage", state.coverage.state.display())
        OutlinedButton(onClick = model::toggleSimulation, shape = RoundedCornerShape(14.dp), colors = ButtonDefaults.outlinedButtonColors(contentColor = Accent)) { Text(if (state.simulationMode) "Exit synthetic demo" else "Use synthetic demo") }
        OutlinedButton(onClick = { model.syncRegion() }, modifier = Modifier.padding(top = 8.dp), shape = RoundedCornerShape(14.dp), colors = ButtonDefaults.outlinedButtonColors(contentColor = Accent)) { Text("Sync Chennai region") }
    }
}

@Composable
private fun MapScreen(state: AppState, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxSize().padding(16.dp)) {
        Text("Local safety map", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Chennai roads · stored on this device", color = Color.Gray)
        Card(Modifier.fillMaxWidth().weight(1f).padding(vertical = 12.dp)) {
            OfflineChennaiMap(Modifier.fillMaxSize(), interactive = true)
        }
        Text("Offline roads only. No live location or incident pins.", color = Color.Gray)
        Text("Pinch to zoom or drag to explore", color = Accent)
        Text("Coverage: ${state.coverage.state.display()}", color = Accent)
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
    Column(modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
        Text("Privacy centre", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        StatusCard("Location", if (state.simulationMode) "Synthetic demo — permission not required" else "Not active outside driving mode")
        StatusCard("Data retention", "No travel history stored")
        StatusCard("Voice", "Simulation / controlled testing only")
        StatusCard("Network", state.connection)
        Text("Settings", style = MaterialTheme.typography.titleLarge, modifier = Modifier.padding(top = 20.dp))
        Text("English / Tamil voice availability depends on offline device voices.")
        Text("No analytics, advertising, account requirement or persistent travel identifier.")
        Spacer(Modifier.height(16.dp))
        OutlinedButton(onClick = model::clearCache) { Text("Clear local advisory cache") }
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
        Column(Modifier.fillMaxSize().safeDrawingPadding().padding(horizontal = 16.dp, vertical = 8.dp)) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text("Driving demo", Modifier.weight(1f), style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                TextButton(onClick = onExit) { Text("Exit") }
            }
            RoutePreview(state, Modifier.weight(1f).fillMaxWidth())
            if (BuildConfig.DEBUG) {
                OutlinedButton(onClick = { village = true }, modifier = Modifier.fillMaxWidth()) {
                    Text("Village crossing / USB speed demo")
                }
            }
            OutlinedButton(onClick = { routes = false }, modifier = Modifier.fillMaxWidth()) {
                Text(if (BuildConfig.DEBUG) "500 m approach / USB video demo" else "500 m approach demo")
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
        modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White)
    ) {
        Row(Modifier.fillMaxWidth().padding(16.dp), horizontalArrangement = Arrangement.SpaceBetween) {
            Text(label, fontWeight = FontWeight.Bold)
            Text(value, color = Accent, modifier = Modifier.weight(1f).padding(start = 16.dp))
        }
    }
}

private fun CoverageState.display() = when (this) { CoverageState.MONITORED -> "Monitored"; CoverageState.LIMITED -> "Limited coverage"; CoverageState.UNKNOWN -> "Unknown coverage"; CoverageState.UNAVAILABLE -> "Source unavailable" }
