package com.roadsentinel.mobile.presentation

import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import com.roadsentinel.mobile.domain.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.json.JSONArray

internal fun Canvas.drawRoute(route: DemoRoute, progress: Int, dx: Float, dy: Float, scale: Float, density: Float, showDemo: Boolean) {
    val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    val path = Path()
    fun x(p: RoutePoint) = dx + p.x * scale
    fun y(p: RoutePoint) = dy + p.y * scale
    route.points.forEachIndexed { i,p ->
        if (i == 0) path.moveTo(x(p),y(p)) else path.lineTo(x(p),y(p))
    }
    paint.style = Paint.Style.STROKE
    paint.strokeJoin = Paint.Join.ROUND
    paint.strokeWidth = 8*density
    paint.color = android.graphics.Color.WHITE
    drawPath(path,paint)
    paint.strokeWidth = 5*density
    paint.color = 0xff145bd7.toInt()
    drawPath(path,paint)
    paint.style = Paint.Style.FILL
    paint.textSize = 12*density
    paint.isFakeBoldText = true
    paint.textAlign = Paint.Align.CENTER
    fun pin(point: RoutePoint, color: Int, label: String, radius: Float) {
        paint.color = android.graphics.Color.WHITE
        drawCircle(x(point),y(point),(radius+2)*density,paint)
        paint.color = color
        drawCircle(x(point),y(point),radius*density,paint)
        paint.color = android.graphics.Color.WHITE
        drawText(label,x(point),y(point)+4*density,paint)
    }
    pin(route.points.last(),0xff086454.toInt(),"B",11f)
    if (showDemo) route.upcoming(progress).forEach {
        pin(route.position(it.meters),0xffaa4008.toInt(),it.number.toString(),10f)
    }
    pin(route.position(progress),0xff145bd7.toInt(),"",7f)
}

@Composable
internal fun RoutePreview(state: AppState, modifier: Modifier) {
    val context = LocalContext.current.applicationContext
    val routes = produceState<List<DemoRoute>?>(null, context) {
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
    if (routes == null) {
        Text("Loading offline destinations…", modifier)
        return
    }
    var query by rememberSaveable { mutableStateOf("") }
    var selected by rememberSaveable { mutableStateOf<String?>(null) }
    val route = routes.find { it.name == selected }
    var progress by rememberSaveable { mutableIntStateOf(0) }
    var playing by rememberSaveable { mutableStateOf(false) }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var now by remember { mutableStateOf(System.currentTimeMillis()/1000) }
    val eligible = state.simulationMode && state.coverage.state == CoverageState.MONITORED &&
        state.coverage.updatedAtEpochSeconds in (now - 3599)..now
    LaunchedEffect(route, playing, lifecycle, state.coverage) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (true) {
                now = System.currentTimeMillis()/1000
                if (!state.simulationMode || state.coverage.state != CoverageState.MONITORED ||
                    state.coverage.updatedAtEpochSeconds !in (now - 3599)..now) {
                    playing = false
                    break
                }
                if (route == null) break
                delay(1000)
                if (playing) {
                    progress = minOf(route.length, progress + maxOf(10,route.length/60))
                    if (progress == route.length) playing = false
                }
            }
        }
    }
    Column(modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Parked simulation only · No GPS or live guidance", style = MaterialTheme.typography.bodySmall)
        if (route == null) {
            Text("From Anna Salai", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
            OutlinedTextField(query, { query = it }, singleLine = true, modifier = Modifier.fillMaxWidth(),
                label = { Text("Where to? Search Chennai areas") })
            val matches = routes.filter { it.name.contains(query.trim(), ignoreCase = true) }
                .sortedBy { if (it.name in listOf("Guindy","Adyar","Teynampet","Mylapore")) 0 else 1 }
            if (matches.isEmpty()) Text("No offline route found. Try another area.")
            matches.take(10).forEach { destination ->
                Card(onClick = { selected = destination.name; progress = 0; playing = false },
                    colors = CardDefaults.cardColors(containerColor = Color.White)) {
                    Row(Modifier.fillMaxWidth().padding(16.dp)) {
                        Text(destination.name, Modifier.weight(1f), fontWeight = FontWeight.Bold)
                        Text("~${destination.length} m")
                    }
                }
            }
            return@Column
        }
        Row(Modifier.fillMaxWidth(), verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
            Text("Anna Salai → ${route.name}", Modifier.weight(1f), fontWeight = FontWeight.Bold)
            TextButton(onClick = { playing = false; selected = null; query = "" }) { Text("Change") }
        }
        var showDemo by rememberSaveable(route.name) { mutableStateOf(false) }
        Card {
            OfflineChennaiMap(Modifier.fillMaxWidth().height(230.dp), route = route.takeIf { eligible }, progress = progress, showDemo = showDemo)
        }
        Text("${route.length-progress} m to destination · Accelerated demo", style = MaterialTheme.typography.bodyMedium)
        LinearProgressIndicator(progress = { progress.toFloat()/route.length }, modifier = Modifier.fillMaxWidth())
        Button(onClick = {
            if (progress == route.length) progress = 0
            playing = !playing
        }, enabled = eligible, modifier = Modifier.fillMaxWidth()) {
            Text(when { playing -> "Pause"; progress == route.length -> "Replay"; progress > 0 -> "Resume"; else -> "Start route preview" })
        }
        TextButton(onClick = { showDemo = !showDemo }) {
            Text(if (showDemo) "Hide simulated obstacles" else "Show simulated obstacles")
        }
        if (!eligible) {
            Text("Demo coverage unavailable. Road conditions are unknown.")
        } else if (!showDemo) {
            Text("No exact crash locations available for this route. Current conditions unknown.")
            CrashHistory()
        } else {
            val upcoming = route.upcoming(progress)
            Text(when {
                progress == route.length -> "Demo complete"
                upcoming.isEmpty() -> "No further simulated obstacles. Conditions unknown."
                else -> "Simulated obstacles ahead"
            }, fontWeight = FontWeight.Bold)
            upcoming.forEachIndexed { index, obstacle ->
                Card(colors = CardDefaults.cardColors(containerColor = if (index == 0) Color(0xffffefd8) else Color.White)) {
                    Row(Modifier.fillMaxWidth().padding(12.dp)) {
                        Text("${obstacle.number}. ${obstacle.title}", Modifier.weight(1f))
                        Text("${obstacle.meters-progress} m", fontWeight = FontWeight.Bold)
                    }
                }
            }
        }
        Text("Illustrative route to the area. One-way rules and turn restrictions are not applied.", style = MaterialTheme.typography.bodySmall)
    }
}
