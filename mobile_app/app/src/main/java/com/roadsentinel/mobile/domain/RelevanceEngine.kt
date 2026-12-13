package com.roadsentinel.mobile.domain

import kotlin.math.abs

class RelevanceEngine(private val nowEpochSeconds: () -> Long) {
    fun evaluate(advisory: Advisory, location: DeviceLocation?, roadSegmentId: String?, direction: String?): RelevanceDecision {
        if (!advisory.verified) return RelevanceDecision(false, "NOT_VERIFIED", "Only verified advisories can be considered.")
        if (advisory.expiresAtEpochSeconds <= nowEpochSeconds()) return RelevanceDecision(false, "EXPIRED", "This advisory has expired.")
        if (location == null || location.accuracyMeters > 100f) return RelevanceDecision(false, "INSUFFICIENT_LOCATION_ACCURACY", "Location accuracy is insufficient for a safe relevance decision.")
        if (roadSegmentId != null && roadSegmentId != advisory.segmentId) return RelevanceDecision(false, "DIFFERENT_ROAD", "The matched road is different from this advisory.")
        if (direction != null && advisory.direction != "unknown" && direction != advisory.direction) return RelevanceDecision(false, "OPPOSITE_DIRECTION", "The advisory applies to the other travel direction.")
        if (advisory.distanceMeters != null && advisory.distanceMeters < -5) return RelevanceDecision(false, "ALREADY_PASSED", "The advisory is behind the current position.")
        return RelevanceDecision(true, "RELEVANT_ADVISORY", "Verified advisory matches the local road context.")
    }
}
