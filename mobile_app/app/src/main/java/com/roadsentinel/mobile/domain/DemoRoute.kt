package com.roadsentinel.mobile.domain

data class RoutePoint(val x: Float, val y: Float, val meters: Int)
data class DemoObstacle(val number: Int, val title: String, val meters: Int)

class DemoRoute(val name: String, val points: List<RoutePoint>) {
    val length = points.last().meters
    val obstacles = listOf(
        DemoObstacle(1, "Stopped truck", length / 5),
        DemoObstacle(2, "Roadworks", length / 2),
        DemoObstacle(3, "Lane closure", length * 4 / 5)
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
