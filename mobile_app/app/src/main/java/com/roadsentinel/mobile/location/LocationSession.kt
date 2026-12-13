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

    fun hasForegroundPermission(): Boolean = ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED || ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED

    @SuppressLint("MissingPermission")
    fun start(onLocation: (DeviceLocation) -> Unit): Boolean {
        if (!hasForegroundPermission()) return false
        stop()
        val callback = LocationListener { value: Location ->
            onLocation(DeviceLocation(value.latitude, value.longitude, value.accuracy, if (value.hasBearing()) value.bearing else null, if (value.hasSpeed()) value.speed else null, value.time / 1000))
        }
        listener = callback
        manager.requestLocationUpdates(LocationManager.PASSIVE_PROVIDER, 5_000L, 10f, callback)
        return true
    }

    fun stop() {
        listener?.let { manager.removeUpdates(it) }
        listener = null
    }
}
