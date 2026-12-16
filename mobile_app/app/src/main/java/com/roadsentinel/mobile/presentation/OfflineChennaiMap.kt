package com.roadsentinel.mobile.presentation

import android.content.Context
import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import org.json.JSONArray
import org.json.JSONObject

private data class RoadLine(val points: List<Pair<Double, Double>>, val name: String)

@Composable
fun OfflineChennaiMap(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val roads = remember { loadRoadLines(context) }

    Canvas(modifier) {
        drawRect(Color(0xFFEAF3F5))
        if (roads.isEmpty()) return@Canvas

        val allPoints = roads.flatMap { it.points }
        val minLon = allPoints.minOf { it.first }
        val maxLon = allPoints.maxOf { it.first }
        val minLat = allPoints.minOf { it.second }
        val maxLat = allPoints.maxOf { it.second }
        val lonRange = (maxLon - minLon).coerceAtLeast(0.0001)
        val latRange = (maxLat - minLat).coerceAtLeast(0.0001)
        val padding = 22f
        val scale = minOf((size.width - padding * 2) / lonRange.toFloat(), (size.height - padding * 2) / latRange.toFloat())
        val mapWidth = lonRange.toFloat() * scale
        val mapHeight = latRange.toFloat() * scale
        val left = (size.width - mapWidth) / 2f
        val top = (size.height - mapHeight) / 2f

        roads.sortedBy { it.isMajorRoad() }.forEach { road ->
            if (road.points.size < 2) return@forEach
            val path = Path()
            road.points.forEachIndexed { index, point ->
                val x = left + ((point.first - minLon).toFloat() * scale)
                val y = top + ((maxLat - point.second).toFloat() * scale)
                if (index == 0) path.moveTo(x, y) else path.lineTo(x, y)
            }
            val roadColor = if (road.isMajorRoad()) Color(0xFF2C7481) else Color(0xFF9CB9C0)
            val roadWidth = if (road.isMajorRoad()) 3.2f else 1.25f
            drawPath(path, roadColor, style = Stroke(width = roadWidth, cap = StrokeCap.Round))
        }

        val center = Offset(size.width * 0.53f, size.height * 0.52f)
        drawCircle(Color(0xFF008C95).copy(alpha = 0.18f), radius = 15f, center = center)
        drawCircle(Color(0xFF008C95), radius = 6f, center = center)
        drawCircle(Color.White, radius = 2.5f, center = center)
    }
}

private fun loadRoadLines(context: Context): List<RoadLine> = runCatching {
    val root = JSONObject(context.assets.open("chennai_roads.geojson").bufferedReader().use { it.readText() })
    val features = root.getJSONArray("features")
    buildList {
        for (index in 0 until features.length()) {
            val geometry = features.getJSONObject(index).optJSONObject("geometry") ?: continue
            when (geometry.optString("type")) {
                "LineString" -> add(RoadLine(readLine(geometry.optJSONArray("coordinates")), roadName(features.getJSONObject(index))))
                "MultiLineString" -> {
                    val lines = geometry.optJSONArray("coordinates") ?: continue
                    for (lineIndex in 0 until lines.length()) {
                        add(RoadLine(readLine(lines.optJSONArray(lineIndex)), roadName(features.getJSONObject(index))))
                    }
                }
            }
        }
    }.filter { it.points.size > 1 }
}.getOrDefault(emptyList())

private fun roadName(feature: JSONObject): String =
    feature.optJSONObject("properties")?.optString("road_name").orEmpty()

private fun RoadLine.isMajorRoad(): Boolean {
    val normalized = name.lowercase()
    return normalized.contains("highway") || normalized.contains("road") ||
        normalized.contains("salai") || normalized.contains("avenue") ||
        normalized.contains("bypass") || normalized.contains("express") ||
        normalized.contains("main")
}

private fun readLine(coordinates: JSONArray?): List<Pair<Double, Double>> {
    if (coordinates == null) return emptyList()
    return buildList {
        for (index in 0 until coordinates.length()) {
            val coordinate = coordinates.optJSONArray(index) ?: continue
            if (coordinate.length() >= 2) add(coordinate.optDouble(0) to coordinate.optDouble(1))
        }
    }
}
