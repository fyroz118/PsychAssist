package com.fyroz.psychassist.data

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

@Database(entities = [DrugEntity::class, ProtocolEntity::class, EpiObservation::class, ClinicalNote::class], version = 1, exportSchema = true)
abstract class PsychAssistDatabase : RoomDatabase() {
    abstract fun dao(): PsychAssistDao

    companion object {
        @Volatile private var INSTANCE: PsychAssistDatabase? = null
        fun get(context: Context): PsychAssistDatabase = INSTANCE ?: synchronized(this) {
            INSTANCE ?: Room.databaseBuilder(context.applicationContext, PsychAssistDatabase::class.java, "psychassist-local.db")
                .fallbackToDestructiveMigration()
                .build().also { INSTANCE = it }
        }
    }
}
