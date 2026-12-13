package com.roadsentinel.mobile.data

import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters

class AdvisorySyncWorker(context: Context, parameters: WorkerParameters) : CoroutineWorker(context, parameters) {
    override suspend fun doWork(): Result {
        val regionId = inputData.getString("region_id") ?: return Result.failure()
        val database = LocalDatabase.create(applicationContext)
        return BackendRepository(database).syncRegion(regionId).fold(
            onSuccess = { Result.success() },
            onFailure = { if (runAttemptCount < 2) Result.retry() else Result.failure() },
        )
    }
}
