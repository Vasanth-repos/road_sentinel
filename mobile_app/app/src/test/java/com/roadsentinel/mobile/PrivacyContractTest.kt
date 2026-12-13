package com.roadsentinel.mobile

import com.roadsentinel.mobile.domain.DeviceLocation
import org.junit.Assert.assertTrue
import org.junit.Test

class PrivacyContractTest {
    @Test fun locationValueHasNoPersistenceOrIdentityFields() {
        val fields = DeviceLocation::class.java.declaredFields.map { it.name }.toSet()
        assertTrue(fields.containsAll(setOf("latitude", "longitude", "accuracyMeters", "capturedAtEpochSeconds")))
        assertTrue(fields.none { it.contains("user", ignoreCase = true) || it.contains("route", ignoreCase = true) || it.contains("deviceId", ignoreCase = true) })
    }
}
