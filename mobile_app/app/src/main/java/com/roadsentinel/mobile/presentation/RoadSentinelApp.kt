package com.roadsentinel.mobile.presentation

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

private val Teal = Color(0xFF008C95)
private val AppBackground = Color(0xFFF5F7F8)
private val Ink = Color(0xFF172126)
private val Muted = Color(0xFF65747A)
private val AppColors = lightColorScheme(
    primary = Teal,
    onPrimary = Color.White,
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
    var tab by remember { mutableStateOf("Home") }
    Scaffold(containerColor = AppBackground, bottomBar = {
        Row(Modifier.fillMaxWidth().background(Color.White).padding(vertical = 8.dp), horizontalArrangement = Arrangement.SpaceEvenly) {
            listOf("Home", "Map", "Advisories", "Settings").forEach { item ->
                TextButton(onClick = { tab = item }) { Text(if (tab == item) "● $item" else item, color = if (tab == item) Teal else Color.DarkGray) }
            }
        }
    }) { padding ->
        when (tab) {
            "Map" -> MapScreen(state, Modifier.padding(padding))
            "Advisories" -> AdvisoryList(state, model, Modifier.padding(padding))
            "Settings" -> SettingsScreen(state, model, Modifier.padding(padding))
            else -> HomeScreen(state, model, Modifier.padding(padding))
        }
    }
}

@Composable
private fun OnboardingScreen(onComplete: () -> Unit) {
    Column(Modifier.fillMaxSize().padding(24.dp), verticalArrangement = Arrangement.Center) {
        Text("Road Sentinel", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold, color = Teal)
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
            colors = ButtonDefaults.buttonColors(containerColor = Teal)
        ) { Text("Continue") }
    }
}

@Composable
private fun HomeScreen(state: AppState, model: AppViewModel, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
        Text("Road Sentinel", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
        Text("Local safety view", color = Color.Gray)
        Spacer(Modifier.height(16.dp))
        StatusCard("Connection", state.connection)
        StatusCard("Coverage", state.coverage.state.display())
        StatusCard("Privacy", "No location permission needed for demo")
        Spacer(Modifier.height(12.dp))
        if (state.advisories.isEmpty()) {
            Card(Modifier.fillMaxWidth()) { Column(Modifier.padding(16.dp)) { Text("No verified advisory loaded", fontWeight = FontWeight.Bold); Text("This is not a safe-road indicator. Coverage is ${state.coverage.state.display()}.") } }
        } else state.advisories.forEach { AdvisoryCard(it) { model.select(it) } }
        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = model::toggleDriving, shape = RoundedCornerShape(14.dp)) { Text(if (state.drivingMode) "End driving mode" else "Start driving mode") }
            OutlinedButton(onClick = model::toggleSimulation, shape = RoundedCornerShape(14.dp), colors = ButtonDefaults.outlinedButtonColors(contentColor = Teal)) { Text(if (state.simulationMode) "Synthetic demo on" else "Use synthetic demo") }
        }
        OutlinedButton(onClick = { model.syncRegion() }, modifier = Modifier.padding(top = 8.dp), shape = RoundedCornerShape(14.dp), colors = ButtonDefaults.outlinedButtonColors(contentColor = Teal)) { Text("Sync Chennai region") }
        if (state.drivingMode) DrivingMode(state)
    }
}

@Composable
private fun MapScreen(state: AppState, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxSize().padding(16.dp)) {
        Text("Local safety map", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Chennai roads · stored on this device", color = Color.Gray)
        Card(Modifier.fillMaxWidth().weight(1f).padding(vertical = 12.dp)) {
            OfflineChennaiMap(Modifier.fillMaxSize())
        }
        Text("Offline map · synthetic advisory layer · no map network request", color = Color.Gray)
        Text("━━ Major roads    ─ Local streets", color = Teal)
        Text("Coverage: ${state.coverage.state.display()}", color = Teal)
    }
}

@Composable
private fun AdvisoryList(state: AppState, model: AppViewModel, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
        Text("Verified advisories", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(12.dp))
        if (state.advisories.isEmpty()) Text("No eligible advisory is cached. This does not indicate that roads are clear.")
        state.advisories.forEach { AdvisoryCard(it) { model.select(it) } }
        state.selectedAdvisory?.let { AdvisoryDetails(it) { model.clearSelected() } }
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
private fun DrivingMode(state: AppState) {
    Card(Modifier.fillMaxWidth().padding(top = 16.dp)) { Column(Modifier.padding(18.dp)) { Text("DRIVING MODE", color = Teal, fontWeight = FontWeight.Bold); Text("Keep attention on the road. No touch acknowledgement is required."); Text("Coverage: ${state.coverage.state.display()}"); Text("Voice: simulation only") } }
}

@Composable
private fun AdvisoryCard(advisory: Advisory, onClick: () -> Unit) {
    Card(onClick = onClick, modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp)) { Column(Modifier.padding(16.dp)) { Text("⚠ ${advisory.type}", fontWeight = FontWeight.Bold); Text("${advisory.segmentId} • ${advisory.direction}"); Text(if (advisory.verified) "Verified road metadata" else "Not eligible", color = if (advisory.verified) Color(0xFF16853A) else Color.Red) } }
}

@Composable
private fun AdvisoryDetails(advisory: Advisory, onClose: () -> Unit) {
    Card(Modifier.fillMaxWidth().padding(top = 16.dp)) { Column(Modifier.padding(16.dp)) { Text("Advisory details", fontWeight = FontWeight.Bold); Text("Type: ${advisory.type}"); Text("Road: ${advisory.segmentId}"); Text("Direction: ${advisory.direction}"); Text("Verified: ${advisory.verified}"); TextButton(onClick = onClose) { Text("Close") } } }
}

@Composable
private fun StatusCard(label: String, value: String) {
    Card(
        modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White)
    ) {
        Row(Modifier.fillMaxWidth().padding(16.dp), horizontalArrangement = Arrangement.SpaceBetween) {
            Text(label, fontWeight = FontWeight.Bold)
            Text(value, color = Teal)
        }
    }
}

private fun CoverageState.display() = when (this) { CoverageState.MONITORED -> "Monitored"; CoverageState.LIMITED -> "Limited coverage"; CoverageState.UNKNOWN -> "Unknown coverage"; CoverageState.UNAVAILABLE -> "Source unavailable" }
