package com.roadsentinel.mobile.domain

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.delay

class SimulationEngine {
    fun approachingObstruction(): Flow<DeviceLocation> = flow {
        for (step in 0..5) {
            emit(DeviceLocation(13.0358, 80.2447, 8f, 90f, 8f, 1_700_000_000L + step))
            delay(50)
        }
    }
}
