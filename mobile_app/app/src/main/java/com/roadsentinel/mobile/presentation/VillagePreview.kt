package com.roadsentinel.mobile.presentation

import android.os.SystemClock
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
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

    Column(Modifier.fillMaxSize().safeDrawingPadding().verticalScroll(rememberScrollState()).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)) {
        TextButton(onClick = onBack) { Text("Back to destinations") }
        Text("Village crossing", style = MaterialTheme.typography.headlineMedium)
        Text("Eastbound · Synthetic route · No GPS or live guidance")
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text("A   Upstream    →    B   Board    →    C   Crossing")
                LinearProgressIndicator(progress = { distance / VillageApproach.CROSSING.toFloat() },
                    modifier = Modifier.fillMaxWidth().height(8.dp))
                Text(when {
                    approaching -> "${VillageApproach.BOARD - distance} m to feedback board"
                    distance < VillageApproach.CROSSING -> "${VillageApproach.CROSSING - distance} m to crossing"
                    else -> "Crossing reached · Demo complete"
                })
            }
        }
        Text(when {
            !approaching -> "Board passed"
            !connected -> "Waiting for local demo API"
            VillageApproach.visible(distance, now, expiry) -> "Simulated board · SLOW DOWN"
            else -> "No active demo message · Conditions unknown"
        }, style = MaterialTheme.typography.titleLarge)
        Text("In the dashboard, open Rural speeds and resample a scene. The simulated board does not measure your speed.")
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Button(onClick = { running = !running }, enabled = distance < VillageApproach.CROSSING) {
                Text(if (running) "Pause" else "Start approach")
            }
            OutlinedButton(onClick = { running = false; distance = 0 }) { Text("Reset") }
        }
    }
}
