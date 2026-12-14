package com.roadsentinel.mobile.data

import androidx.room.withTransaction
import com.roadsentinel.mobile.BuildConfig
import com.roadsentinel.mobile.domain.Advisory
import com.roadsentinel.mobile.domain.Coverage
import com.roadsentinel.mobile.domain.CoverageState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.Response
import retrofit2.http.GET
import retrofit2.http.Path
import retrofit2.http.Url
import okhttp3.ResponseBody
import org.json.JSONArray

interface RoadSentinelApi {
    @GET("api/v1/system/status")
    suspend fun systemStatus(): Response<ResponseBody>

    @GET
    suspend fun regionAdvisories(@Url url: String): Response<ResponseBody>
}

class BackendRepository(private val database: LocalDatabase) {
    private val api = Retrofit.Builder().baseUrl(BuildConfig.BACKEND_BASE_URL).client(OkHttpClient()).build().create(RoadSentinelApi::class.java)

    suspend fun syncRegion(regionId: String): Result<Coverage> = withContext(Dispatchers.IO) {
        runCatching {
            val response = api.systemStatus()
            if (!response.isSuccessful) error("backend status ${response.code()}")
            val advisoryResponse = api.regionAdvisories("api/v1/regions/$regionId/advisories")
            if (!advisoryResponse.isSuccessful) error("regional advisory sync ${advisoryResponse.code()}")
            val body = advisoryResponse.body()?.string() ?: "[]"
            val array = JSONArray(body)
            val cached = buildList {
                for (index in 0 until array.length()) {
                    val item = array.getJSONObject(index)
                    add(AdvisoryEntity(
                        id = item.optString("advisory_id", item.optString("hazard_id")),
                        segmentId = item.optString("road_segment_id", "unknown"),
                        type = item.optString("advisory_type", "verified road advisory"),
                        direction = item.optString("applicable_direction", "unknown"),
                        verified = true,
                        observedAtEpochSeconds = System.currentTimeMillis() / 1000,
                        expiresAtEpochSeconds = System.currentTimeMillis() / 1000 + 3600,
                    ))
                }
            }
            database.withTransaction { database.advisories().clear(); database.advisories().replaceAll(cached) }
            Coverage(CoverageState.MONITORED, System.currentTimeMillis() / 1000)
        }
    }

    suspend fun cachedAdvisories(now: Long): List<Advisory> = database.advisories().valid(now).map { it.toDomain() }

    suspend fun seedSyntheticDemo(): Coverage = withContext(Dispatchers.IO) {
        val now = System.currentTimeMillis() / 1000
        database.withTransaction {
            database.advisories().replaceAll(listOf(AdvisoryEntity(
                id = "synthetic-chennai-obstruction",
                segmentId = "chennai-anna-salai-eastbound",
                type = "Stationary obstruction ahead",
                direction = "eastbound",
                verified = true,
                observedAtEpochSeconds = now,
                expiresAtEpochSeconds = now + 3600,
            )))
        }
        Coverage(CoverageState.MONITORED, now)
    }

    suspend fun clearCache() = database.advisories().clear()
}
