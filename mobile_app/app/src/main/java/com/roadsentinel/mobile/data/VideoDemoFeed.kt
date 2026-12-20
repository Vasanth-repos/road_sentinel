package com.roadsentinel.mobile.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.util.concurrent.TimeUnit

object VideoDemoFeed {
    private val preview = Request.Builder().url("http://127.0.0.1:8000/api/v1/corridor-demo/preview").build()

    suspend fun villageExpiry(): Long = withContext(Dispatchers.IO) {
        val start = android.os.SystemClock.elapsedRealtime()
        client.newCall(preview).execute().use { response ->
            check(response.isSuccessful)
            val body = JSONObject(response.body?.string() ?: error("Missing preview"))
            com.roadsentinel.mobile.domain.VillageApproach.expiry(
                body.get("synthetic") == true, body.getString("corridor"), body.getString("direction"),
                (body.get("warning_ms") as Int).toLong(), start
            )
        }
    }

    private val client = OkHttpClient.Builder().followRedirects(false)
        .callTimeout(2, TimeUnit.SECONDS).build()
    private val request = Request.Builder().url("http://127.0.0.1:8000/api/v1/video-demo/alert").build()

    suspend fun expiry(): Long = withContext(Dispatchers.IO) {
        client.newCall(request).execute().use { response ->
            check(response.isSuccessful)
            val body = JSONObject(response.body?.string() ?: error("No demo response"))
            check(body.getBoolean("demo") && body.has("event"))
            if (body.isNull("event")) return@withContext 0L
            check(body.getString("segment") == "segment-anna-salai" &&
                body.getString("direction") == "eastbound" && body.getString("event").startsWith("demo-"))
            val expires = body.getLong("expires")
            val now = System.currentTimeMillis() / 1000
            check(expires <= now + 120)
            expires
        }
    }
}
