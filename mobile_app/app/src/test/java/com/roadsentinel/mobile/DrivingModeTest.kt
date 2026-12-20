package com.roadsentinel.mobile

import com.roadsentinel.mobile.domain.*
import org.junit.Assert.*
import org.junit.Test

class DrivingModeTest {
    @Test fun villagePreviewOnlyBeforeBoardAndBeforeExpiry() {
        val end = VillageApproach.expiry(true, "village-east-v1", "eastbound", 8000L, 100L)
        assertTrue(VillageApproach.visible(299, 8099L, end))
        assertFalse(VillageApproach.visible(300, 8099L, end))
        assertFalse(VillageApproach.visible(0, 8100L, end))
        assertFalse(VillageApproach.visible(0, 8101L, end))
    }

    @Test fun villagePreviewRejectsUnrelatedMessages() {
        fun expiry(demo: Boolean = true, road: String = "village-east-v1", direction: String = "eastbound",
                   ttl: Long = 1000) = VillageApproach.expiry(demo, road, direction, ttl, 100)
        assertEquals(0L, expiry(demo = false))
        assertEquals(0L, expiry(road = "segment-anna-salai"))
        assertEquals(0L, expiry(direction = "westbound"))
        assertEquals(0L, expiry(ttl = 8001))
        assertEquals(0L, expiry(ttl = 0))
    }

    private val advisory = Advisory("synthetic-chennai-obstruction", "chennai-anna-salai-eastbound",
        "Stationary obstruction ahead", "eastbound", true, 100, 3700)
    private val state = AppState(coverage = Coverage(CoverageState.MONITORED, 100), advisories = listOf(advisory))

    @Test fun simulatedApproachEndsWithoutGoingNegative() {
        assertEquals(500, SimulationEngine.remainingMeters(0))
        assertEquals(100, SimulationEngine.remainingMeters(40))
        assertEquals(0, SimulationEngine.remainingMeters(50))
        assertEquals(0, SimulationEngine.remainingMeters(90))
    }

    @Test fun onlyCurrentMatchingDemoCanAppear() {
        assertEquals(advisory, SimulationEngine.drivingAdvisory(state, 100))
        assertNull(SimulationEngine.drivingAdvisory(state.copy(simulationMode = false), 100))
        for (invalid in listOf(advisory.copy(verified = false), advisory.copy(direction = "westbound"),
            advisory.copy(segmentId = "other"), advisory.copy(id = "backend"),
            advisory.copy(observedAtEpochSeconds = 101), advisory.copy(expiresAtEpochSeconds = 100))) {
            assertNull(SimulationEngine.drivingAdvisory(state.copy(advisories = listOf(invalid)), 100))
        }
    }

    @Test fun unavailableOrStaleCoverageSuppressesAlerts() {
        for (coverage in CoverageState.entries.filterNot { it == CoverageState.MONITORED }) {
            assertNull(SimulationEngine.drivingAdvisory(state.copy(coverage = Coverage(coverage, 100)), 100))
        }
        assertNull(SimulationEngine.drivingAdvisory(state.copy(coverage = Coverage(CoverageState.MONITORED, 0)), 3600))
    }

    @Test fun routeOrdersAndClearsObstacles() {
        val route = DemoRoute("Sample", listOf(RoutePoint(0f,0f,0),RoutePoint(100f,0f,400),RoutePoint(100f,600f,1000)))
        assertEquals(listOf(200,500,800), route.upcoming(0).map { it.meters })
        assertEquals(listOf(2,3), route.upcoming(200).map { it.number })
        assertEquals(3, route.upcoming(799).single().number)
        assertTrue(route.upcoming(800).isEmpty())
        assertEquals(RoutePoint(100f,100f,500), route.position(500))
        assertEquals(route.points.last(), route.position(1100))
    }

    @Test fun projectionAndVoiceAnnouncementMatchOfflineMap() {
        assertTrue(ChennaiMapProjection.isInsideMap(13.06, 80.24))
        assertFalse(ChennaiMapProjection.isInsideMap(28.61, 77.21))
        val (x, y) = ChennaiMapProjection.toMapCoords(13.06, 80.24)
        assertEquals(0f, x, 0.01f)
        assertEquals(0f, y, 0.01f)
        val obstacle = DemoObstacle(1, "Stopped truck", 240)
        assertEquals("Demo hazard ahead. Stopped truck in 250 meters.", ChennaiMapProjection.nextHazardAnnouncement(obstacle, 240))
        assertEquals("Demo hazard ahead. Stopped truck in 500 meters.", ChennaiMapProjection.nextHazardAnnouncement(obstacle, 500))
        assertNull(ChennaiMapProjection.nextHazardAnnouncement(obstacle, 501))
        assertNull(ChennaiMapProjection.nextHazardAnnouncement(obstacle, 0))
    }

    @Test fun tripCatalogExcludesStartFromEndAndBuildsHazards() {
        for (start in DemoTripCatalog.startPoints) {
            val ends = DemoTripCatalog.endOptionsFor(start)
            assertFalse(start in ends)
            val hazards = DemoTripCatalog.hazardsFor(start, ends.first(), 1500)
            assertEquals(3, hazards.size)
            assertTrue(hazards.all { it.category.isNotBlank() && it.action.isNotBlank() && it.description.isNotBlank() })
        }
    }
}
