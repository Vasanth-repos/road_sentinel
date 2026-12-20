package com.roadsentinel.mobile.domain

data class RoutePoint(val x: Float, val y: Float, val meters: Int)
data class DemoObstacle(
    val number: Int,
    val title: String,
    val meters: Int,
    val category: String = "Active lane obstruction",
    val severity: String = "High",
    val action: String = "Slow down and proceed with caution",
    val description: String = "Simulated roadside hazard fixture for parked demonstration only.",
)

/** Curated Chennai start/end options for the Driving Mode demo picker. */
object DemoTripCatalog {
    val startPoints = listOf("Anna Salai", "Guindy", "Adyar", "Teynampet")
    val endPoints = listOf("Guindy", "Adyar", "Teynampet", "Mylapore")

    fun endOptionsFor(start: String): List<String> = endPoints.filter { it != start }

    fun hazardsFor(start: String, end: String, length: Int): List<DemoObstacle> {
        val safeLen = maxOf(length, 500)
        return when ("$start->$end") {
            "Anna Salai->Guindy", "Teynampet->Guindy" -> listOf(
                DemoObstacle(1, "Stopped truck in active lane", safeLen / 5, "Stationary vehicle", "High",
                    "Reduce speed and merge right", "Heavy cargo truck stationary in the left active lane (simulated camera-validated fixture)."),
                DemoObstacle(2, "Roadworks lane taper", safeLen / 2, "Work zone", "Medium",
                    "Keep left lane clear and follow cones", "Temporary surface repair narrowing one carriageway lane (simulated fixture)."),
                DemoObstacle(3, "Temporary lane closure", safeLen * 4 / 5, "Lane closure", "High",
                    "Prepare to slow down ahead", "Coned-off lane closure approaching junction (simulated fixture)."),
            )
            "Anna Salai->Adyar", "Guindy->Adyar" -> listOf(
                DemoObstacle(1, "Breakdown bus ahead", safeLen / 5, "Stationary vehicle", "High",
                    "Slow down and watch merging traffic", "Disabled passenger bus occupying part of the left lane (simulated fixture)."),
                DemoObstacle(2, "Poor night visibility zone", safeLen / 2, "Visibility hazard", "Medium",
                    "Use low beam and maintain safe gap", "Reduced streetlight illumination reported along stretch (simulated fixture)."),
                DemoObstacle(3, "Waterlogging patch", safeLen * 4 / 5, "Surface hazard", "Medium",
                    "Reduce speed to avoid skidding", "Standing rainwater across kerb lane near bridge approach (simulated fixture)."),
            )
            else -> listOf(
                DemoObstacle(1, "Roadside parked delivery van", safeLen / 5, "Illegal parking", "Medium",
                    "Ease off throttle and check blind spot", "Unplanned stop protruding into the active lane (simulated fixture)."),
                DemoObstacle(2, "Active-lane stalled vehicle", safeLen / 2, "Stationary vehicle", "High",
                    "Reduce speed early and change lane safely", "Stationary vehicle detected past bend with limited sightline (simulated fixture)."),
                DemoObstacle(3, "Congestion tailback ahead", safeLen * 4 / 5, "Traffic queue", "Medium",
                    "Increase following distance", "Sudden slow-moving traffic queue near signal approach (simulated fixture)."),
            )
        }
    }
}

/** Matches the projection used by mobile_app/build-chennai-map.cjs for chennai_map.bin. */
object ChennaiMapProjection {
    const val MIN_LON = 79.99
    const val MAX_LON = 80.39
    const val MIN_LAT = 12.79
    const val MAX_LAT = 13.32

    fun isInsideMap(lat: Double, lon: Double): Boolean =
        lon in MIN_LON..MAX_LON && lat in MIN_LAT..MAX_LAT

    fun toMapCoords(lat: Double, lon: Double): Pair<Float, Float> =
        ((lon - 80.24) * 97400.0).toFloat() to ((13.06 - lat) * 100000.0).toFloat()

    const val ALERT_WINDOW_METERS = 500

    /** Builds a concise voice announcement only when the next hazard is within 500 m. */
    fun nextHazardAnnouncement(obstacle: DemoObstacle, remainingMeters: Int): String? {
        if (remainingMeters <= 0 || remainingMeters > ALERT_WINDOW_METERS) return null
        val rounded = if (remainingMeters >= 100) ((remainingMeters + 25) / 50) * 50 else remainingMeters
        return "Demo hazard ahead. ${obstacle.title} in $rounded meters."
    }
}

class DemoRoute(
    val name: String,
    val points: List<RoutePoint>,
    val startName: String = "Anna Salai",
    customObstacles: List<DemoObstacle>? = null,
) {
    val length = points.last().meters
    val obstacles = customObstacles ?: listOf(
        DemoObstacle(1, "Stopped truck", length / 5),
        DemoObstacle(2, "Roadworks", length / 2),
        DemoObstacle(3, "Lane closure", length * 4 / 5),
    )

    fun upcoming(progress: Int) = obstacles.filter { it.meters > progress }

    fun position(progress: Int): RoutePoint {
        if (progress <= 0) return points.first()
        if (progress >= length) return points.last()
        val i = points.indexOfFirst { it.meters >= progress }
        val a = points[i - 1]
        val b = points[i]
        val fraction = (progress - a.meters).toFloat() / (b.meters - a.meters)
        return RoutePoint(a.x + (b.x - a.x) * fraction, a.y + (b.y - a.y) * fraction, progress)
    }
}
