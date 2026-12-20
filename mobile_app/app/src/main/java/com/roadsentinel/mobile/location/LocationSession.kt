package com.roadsentinel.mobile.location

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import androidx.core.content.ContextCompat
import com.roadsentinel.mobile.domain.DeviceLocation

class LocationSession(private val context: Context) {
    private val manager = context.getSystemService(LocationManager::class.java)
    private var listener: LocationListener? = null

    fun hasForegroundPermission(): Boolean =
        ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED ||
            ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED

    private fun Location.toDeviceLocation(): DeviceLocation = DeviceLocation(
        latitude = latitude,
        longitude = longitude,
        accuracyMeters = accuracy,
        bearingDegrees = if (hasBearing()) bearing else null,
        speedMetersPerSecond = if (hasSpeed()) speed else null,
        capturedAtEpochSeconds = time / 1000,
    )

    @SuppressLint("MissingPermission")
    fun start(onLocation: (DeviceLocation) -> Unit): Boolean {
        if (!hasForegroundPermission() || manager == null) return false
        stop()
        val providers = listOf(
            LocationManager.GPS_PROVIDER,
            LocationManager.NETWORK_PROVIDER,
            LocationManager.PASSIVE_PROVIDER,
        )
        // Immediately emit the freshest last-known fix so the blue dot appears without waiting for a new GPS lock.
        val lastKnown = providers
            .filter { runCatching { manager.isProviderEnabled(it) }.getOrDefault(false) || it == LocationManager.PASSIVE_PROVIDER }
            .mapNotNull { runCatching { manager.getLastKnownLocation(it) }.getOrNull() }
            .maxByOrNull { it.time }
        if (lastKnown != null) {
            onLocation(lastKnown.toDeviceLocation())
        }
        val callback = LocationListener { value: Location ->
            onLocation(value.toDeviceLocation())
        }
        var registered = false
        for (provider in providers) {
            val enabled = runCatching { manager.isProviderEnabled(provider) }.getOrDefault(false)
            if (!enabled && provider != LocationManager.PASSIVE_PROVIDER) continue
            val ok = runCatching {
                manager.requestLocationUpdates(provider, 3_000L, 5f, callback)
                true
            }.getOrDefault(false)
            if (ok) registered = true
        }
        if (registered) {
            listener = callback
        }
        return registered || lastKnown != null
    }

    fun stop() {
        listener?.let { runCatching { manager?.removeUpdates(it) } }
        listener = null
    }
}
