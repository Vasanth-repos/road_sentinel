package com.roadsentinel.mobile.data

import android.content.Context
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Room
import androidx.room.RoomDatabase
import com.roadsentinel.mobile.domain.Advisory

@Entity(tableName = "cached_advisories")
data class AdvisoryEntity(
    @androidx.room.PrimaryKey val id: String,
    val segmentId: String,
    val type: String,
    val direction: String,
    val verified: Boolean,
    val observedAtEpochSeconds: Long,
    val expiresAtEpochSeconds: Long,
)

@Dao
interface AdvisoryDao {
    @Query("SELECT * FROM cached_advisories WHERE expiresAtEpochSeconds > :now")
    suspend fun valid(now: Long): List<AdvisoryEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun replaceAll(items: List<AdvisoryEntity>)

    @Query("DELETE FROM cached_advisories")
    suspend fun clear()
}

@Database(entities = [AdvisoryEntity::class], version = 1, exportSchema = false)
abstract class LocalDatabase : RoomDatabase() {
    abstract fun advisories(): AdvisoryDao

    companion object {
        fun create(context: Context): LocalDatabase = Room.databaseBuilder(context, LocalDatabase::class.java, "road_sentinel_cache.db").build()
    }
}

fun AdvisoryEntity.toDomain() = Advisory(id, segmentId, type, direction, verified, observedAtEpochSeconds, expiresAtEpochSeconds)
