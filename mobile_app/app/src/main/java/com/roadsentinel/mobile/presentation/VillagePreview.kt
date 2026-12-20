package com.roadsentinel.mobile.presentation

import android.os.SystemClock
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import com.roadsentinel.mobile.data.VideoDemoFeed
import com.roadsentinel.mobile.domain.VillageApproach
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
internal fun VillagePreview(onBack: () -> Unit) {
    BackHandler(onBack = onBack)
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var distance by remember { mutableIntStateOf(0) }
    var running by remember { mutableStateOf(false) }
    var expiry by remember { mutableLongStateOf(0) }
    var connected by remember { mutableStateOf(false) }
    var now by remember { mutableLongStateOf(SystemClock.elapsedRealtime()) }
    val approaching = distance < VillageApproach.BOARD
    val warningActive = approaching && connected && VillageApproach.visible(distance, now, expiry)

    LaunchedEffect(lifecycle, approaching) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (approaching) launch {
                try {
                    while (true) {
                        try {
                            expiry = VideoDemoFeed.villageExpiry()
                            now = SystemClock.elapsedRealtime()
                            connected = true
                        } catch (cancel: CancellationException) {
                            throw cancel
                        } catch (_: Exception) {
                            expiry = 0
                            connected = false
                        }
                        delay(1000)
                    }
                } finally {
                    expiry = 0
                    connected = false
                }
            }
            while (true) {
                delay(100)
                now = SystemClock.elapsedRealtime()
                if (running) {
                    distance++
                    if (distance >= VillageApproach.CROSSING) running = false
                }
            }
        }
    }

    Column(
        Modifier.fillMaxSize().safeDrawingPadding().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("Village crossing", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                Text("Eastbound · Synthetic USB speed demo", style = MaterialTheme.typography.bodySmall, color = Color(0xFF51657D))
            }
            FilledTonalButton(onClick = onBack, shape = RoundedCornerShape(10.dp)) { Text("Back") }
        }

        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = Color.White),
            border = BorderStroke(1.dp, Color(0xFFD8E3EE)),
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("A · Upstream", style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold)
                    Text("B · Board", style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold)
                    Text("C · Crossing", style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold)
                }
                LinearProgressIndicator(
                    progress = { distance / VillageApproach.CROSSING.toFloat() },
                    modifier = Modifier.fillMaxWidth().height(10.dp),
                )
                Text(
                    when {
                        approaching -> "${VillageApproach.BOARD - distance} m to feedback board"
                        distance < VillageApproach.CROSSING -> "${VillageApproach.CROSSING - distance} m to crossing"
                        else -> "Crossing reached · Demo complete"
                    },
                    fontWeight = FontWeight.SemiBold,
                )
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(
                containerColor = if (warningActive) Color(0xFFFFE5CC) else Color.White,
            ),
            border = BorderStroke(1.dp, if (warningActive) Color(0xFFE08E68) else Color(0xFFD8E3EE)),
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text(
                    when {
                        !approaching -> "Board passed"
                        !connected -> "Waiting for local demo API"
                        warningActive -> "Simulated board · SLOW DOWN"
                        else -> "No active demo message"
                    },
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = if (warningActive) Color(0xFF9C3211) else Color(0xFF102440),
                )
                Text(
                    "In the dashboard, open Rural speeds and resample a scene. The simulated board does not measure your speed.",
                    style = MaterialTheme.typography.bodySmall,
                    color = Color(0xFF51657D),
                )
            }
        }

        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Button(
                onClick = { running = !running },
                enabled = distance < VillageApproach.CROSSING,
                modifier = Modifier.weight(1f).height(48.dp),
                shape = RoundedCornerShape(12.dp),
            ) {
                Text(if (running) "Pause" else "Start approach", fontWeight = FontWeight.SemiBold)
            }
            OutlinedButton(
                onClick = { running = false; distance = 0 },
                modifier = Modifier.weight(1f).height(48.dp),
                shape = RoundedCornerShape(12.dp),
            ) {
                Text("Reset", fontWeight = FontWeight.SemiBold)
            }
        }
    }
}
