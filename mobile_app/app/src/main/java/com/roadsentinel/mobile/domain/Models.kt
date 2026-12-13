package com.roadsentinel.mobile.domain

data class Advisory(
    val id: String,
    val segmentId: String,
    val type: String,
    val direction: String,
    val verified: Boolean,
    val observedAtEpochSeconds: Long,
    val expiresAtEpochSeconds: Long,
    val distanceMeters: Double? = null,
)

enum class CoverageState { MONITORED, LIMITED, UNKNOWN, UNAVAILABLE }

data class Coverage(val state: CoverageState, val updatedAtEpochSeconds: Long)

data class DeviceLocation(
    val latitude: Double,
    val longitude: Double,
    val accuracyMeters: Float,
    val bearingDegrees: Float?,
    val speedMetersPerSecond: Float?,
    val capturedAtEpochSeconds: Long,
)

data class RelevanceDecision(val relevant: Boolean, val reasonCode: String, val explanation: String)

data class AppState(
    val onboarded: Boolean = false,
    val drivingMode: Boolean = false,
    val simulationMode: Boolean = true,
    val connection: String = "Local simulation",
    val coverage: Coverage = Coverage(CoverageState.UNKNOWN, 0),
    val advisories: List<Advisory> = emptyList(),
    val selectedAdvisory: Advisory? = null,
    val privacyMessage: String = "Location is processed on this device only.",
)
