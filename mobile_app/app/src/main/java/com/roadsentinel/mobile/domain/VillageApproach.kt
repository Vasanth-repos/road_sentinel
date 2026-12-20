package com.roadsentinel.mobile.domain

object VillageApproach {
    const val BOARD = 300
    const val CROSSING = 500

    fun expiry(synthetic: Boolean, corridor: String, direction: String, warningMs: Long, requestedAt: Long): Long =
        if (synthetic && corridor == "village-east-v1" && direction == "eastbound" && warningMs in 1L..8000L)
            requestedAt + warningMs else 0L

    fun visible(distance: Int, now: Long, expiry: Long) =
        distance in 0 until BOARD && now < expiry
}
