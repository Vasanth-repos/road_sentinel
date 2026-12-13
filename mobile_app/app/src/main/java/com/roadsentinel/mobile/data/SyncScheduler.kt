package com.roadsentinel.mobile.data

import android.content.Context
import androidx.work.Constraints
import androidx.work.Data
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.NetworkType
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import java.util.concurrent.TimeUnit

object SyncScheduler {
    fun schedule(context: Context, regionId: String, intervalHours: Long = 6L) {
        require(intervalHours >= 1L)
        val request = PeriodicWorkRequestBuilder<AdvisorySyncWorker>(intervalHours, TimeUnit.HOURS)
            .setInputData(Data.Builder().putString("region_id", regionId).build())
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
            .build()
        WorkManager.getInstance(context).enqueueUniquePeriodicWork("road-sentinel-region-sync", ExistingPeriodicWorkPolicy.UPDATE, request)
    }

    fun cancel(context: Context) { WorkManager.getInstance(context).cancelUniqueWork("road-sentinel-region-sync") }
}
