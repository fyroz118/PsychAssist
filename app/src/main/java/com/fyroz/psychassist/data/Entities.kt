package com.fyroz.psychassist.data

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "drug_reference")
data class DrugEntity(
    @PrimaryKey val genericName: String,
    val drugClass: String,
    val indications: String,
    val cautions: String,
    val monitoring: String,
    val localStatus: String = "Bangladesh registration/availability not verified",
    val source: String = "PsychAssist reference library",
    val reviewedOn: String = "2026-12-30"
)

@Entity(tableName = "treatment_protocol")
data class ProtocolEntity(
    @PrimaryKey val condition: String,
    val overview: String,
    val assessment: String,
    val treatmentPrinciples: String,
    val monitoring: String,
    val escalation: String,
    val source: String
)

@Entity(tableName = "epi_observation")
data class EpiObservation(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val period: String,
    val geography: String,
    val ageGroup: String,
    val sex: String,
    val caseDefinition: String,
    val caseCount: Int,
    val denominator: Long?,
    val source: String,
    val createdAt: Long = System.currentTimeMillis()
)

@Entity(tableName = "clinical_note")
data class ClinicalNote(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val patientCode: String,
    val noteType: String,
    val noteDate: String,
    val content: String,
    val createdAt: Long = System.currentTimeMillis()
)
