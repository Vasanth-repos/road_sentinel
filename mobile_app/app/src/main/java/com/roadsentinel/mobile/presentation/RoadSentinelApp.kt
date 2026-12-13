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
import androidx.compose.material3.Card
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.roadsentinel.mobile.domain.Advisory
import com.roadsentinel.mobile.domain.AppState
import com.roadsentinel.mobile.domain.CoverageState

private val Teal = Color(0xFF008C95)

@Composable
fun RoadSentinelApp(model: AppViewModel = viewModel()) {
    val state by model.state.collectAsState()
    MaterialTheme {
        Surface(modifier = Modifier.fillMaxSize(), color = Color(0xFFF8FAFB)) {
            if (!state.onboarded) OnboardingScreen(model::completeOnboarding) else MainShell(state, model)
        }
    }
}

@Composable
private fun MainShell(state: AppState, model: AppViewModel) {
    var tab by remember { mutableStateOf("Home") }
    Scaffold(bottomBar = {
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
        Text("Location is used only during an active local session. Coverage can be limited or unknown.")
        Spacer(Modifier.height(24.dp))
        Button(onClick = onComplete, modifier = Modifier.fillMaxWidth()) { Text("Continue") }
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
        StatusCard("Privacy", "Location stays on this device")
        Spacer(Modifier.height(12.dp))
        if (state.advisories.isEmpty()) {
            Card(Modifier.fillMaxWidth()) { Column(Modifier.padding(16.dp)) { Text("No verified advisory loaded", fontWeight = FontWeight.Bold); Text("This is not a safe-road indicator. Coverage is ${state.coverage.state.display()}.") } }
        } else state.advisories.forEach { AdvisoryCard(it) { model.select(it) } }
        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = model::toggleDriving) { Text(if (state.drivingMode) "End driving mode" else "Start driving mode") }
            OutlinedButton(onClick = model::toggleSimulation) { Text(if (state.simulationMode) "Simulation on" else "Simulation off") }
        }
        OutlinedButton(onClick = { model.syncRegion() }, modifier = Modifier.padding(top = 8.dp)) { Text("Sync Chennai region") }
        if (state.drivingMode) DrivingMode(state)
    }
}

@Composable
private fun MapScreen(state: AppState, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxSize().padding(16.dp)) {
        Text("Local safety map", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Card(Modifier.fillMaxWidth().weight(1f).padding(vertical = 12.dp)) {
            Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
                Text("CHENNAI", style = MaterialTheme.typography.headlineMedium, color = Teal, fontWeight = FontWeight.Bold)
                Text("Offline road geometry surface", color = Color.Gray)
                Text("Current device position is processed locally", color = Color.Gray)
                Spacer(Modifier.height(18.dp))
                Text("Coverage: ${state.coverage.state.display()}")
                state.advisories.forEach { Text("⚠ ${it.type} • ${it.direction}") }
            }
        }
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
        StatusCard("Location", "Not active outside driving mode")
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
private fun StatusCard(label: String, value: String) { Card(Modifier.fillMaxWidth().padding(vertical = 5.dp)) { Row(Modifier.padding(16.dp), horizontalArrangement = Arrangement.SpaceBetween) { Text(label, fontWeight = FontWeight.Bold); Text(value, color = Teal) } } }

private fun CoverageState.display() = when (this) { CoverageState.MONITORED -> "Monitored"; CoverageState.LIMITED -> "Limited coverage"; CoverageState.UNKNOWN -> "Unknown coverage"; CoverageState.UNAVAILABLE -> "Source unavailable" }
