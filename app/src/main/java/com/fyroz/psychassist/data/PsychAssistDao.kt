package com.fyroz.psychassist.data

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

@Dao
interface PsychAssistDao {
    @Query("SELECT * FROM drug_reference ORDER BY genericName")
    fun observeDrugs(): Flow<List<DrugEntity>>

    @Query("SELECT * FROM drug_reference WHERE genericName LIKE '%' || :q || '%' OR drugClass LIKE '%' || :q || '%' OR indications LIKE '%' || :q || '%' ORDER BY genericName")
    fun searchDrugs(q: String): Flow<List<DrugEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertDrugs(items: List<DrugEntity>)

    @Query("SELECT * FROM treatment_protocol ORDER BY condition")
    fun observeProtocols(): Flow<List<ProtocolEntity>>

    @Query("SELECT * FROM treatment_protocol WHERE condition LIKE '%' || :q || '%' OR overview LIKE '%' || :q || '%' ORDER BY condition")
    fun searchProtocols(q: String): Flow<List<ProtocolEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertProtocols(items: List<ProtocolEntity>)

    @Insert
    suspend fun addObservation(item: EpiObservation): Long

    @Query("SELECT * FROM epi_observation ORDER BY period DESC, geography")
    fun observeObservations(): Flow<List<EpiObservation>>

    @Query("SELECT COUNT(*) FROM epi_observation")
    fun observationCount(): Flow<Int>

    @Query("DELETE FROM epi_observation WHERE id = :id")
    suspend fun deleteObservation(id: Long)

    @Insert
    suspend fun addClinicalNote(item: ClinicalNote): Long

    @Query("SELECT * FROM clinical_note ORDER BY createdAt DESC")
    fun observeNotes(): Flow<List<ClinicalNote>>
}
