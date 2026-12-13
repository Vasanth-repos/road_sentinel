package com.roadsentinel.mobile

import com.roadsentinel.mobile.domain.Advisory
import com.roadsentinel.mobile.domain.DeviceLocation
import com.roadsentinel.mobile.domain.RelevanceEngine
import org.junit.Assert.assertEquals
import org.junit.Test

class RelevanceEngineTest {
    private val now = 1_700_000_000L
    private val engine = RelevanceEngine { now }
    private val location = DeviceLocation(13.0, 80.0, 8f, 90f, 5f, now)

    private fun advisory(expiry: Long = now + 60, verified: Boolean = true) = Advisory("a1", "segment-1", "stationary obstruction", "eastbound", verified, now - 10, expiry)

    @Test fun verifiedMatchingAdvisoryIsRelevant() {
        assertEquals("RELEVANT_ADVISORY", engine.evaluate(advisory(), location, "segment-1", "eastbound").reasonCode)
    }

    @Test fun expiredAdvisoryIsSuppressed() {
        assertEquals("EXPIRED", engine.evaluate(advisory(expiry = now - 1), location, "segment-1", "eastbound").reasonCode)
    }

    @Test fun oppositeDirectionIsSuppressed() {
        assertEquals("OPPOSITE_DIRECTION", engine.evaluate(advisory(), location, "segment-1", "westbound").reasonCode)
    }
}
