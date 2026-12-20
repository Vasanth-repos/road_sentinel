package com.roadsentinel.mobile.domain

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.delay

class SimulationEngine {
    companion object {
        const val START_METERS = 500

        fun drivingAdvisory(state: AppState, now: Long): Advisory? {
            if (!state.simulationMode || state.coverage.state != CoverageState.MONITORED) return null
            if (state.coverage.updatedAtEpochSeconds !in (now - 3599)..now) return null
            return state.advisories.singleOrNull {
                it.id == "synthetic-chennai-obstruction" &&
                    it.segmentId == "chennai-anna-salai-eastbound" && it.direction == "eastbound" &&
                    it.verified && it.observedAtEpochSeconds <= now && now < it.expiresAtEpochSeconds
            }
        }

        fun remainingMeters(elapsedSeconds: Int): Int =
            START_METERS - elapsedSeconds.coerceIn(0, START_METERS / 10) * 10
    }

    fun approachingObstruction(): Flow<DeviceLocation> = flow {
        for (step in 0..5) {
            emit(DeviceLocation(13.0358, 80.2447, 8f, 90f, 8f, 1_700_000_000L + step))
            delay(50)
        }
    }
}
