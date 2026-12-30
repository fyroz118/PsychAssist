package com.fyroz.psychassist

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.navigation.compose.*

private data class Module(val title: String, val detail: String, val route: String)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { PsychAssistApp() }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun PsychAssistApp() {
    val nav = rememberNavController()
    val modules = listOf(
        Module("Clinical workspace", "Assessments, psychiatric history, MSE, safety planning and reports.", "clinical"),
        Module("Drug & treatment reference", "Medication profiles, treatment pathways and guideline sources.", "treatment"),
        Module("Mental-health epidemiology", "Surveillance, indicators, data quality, analysis and reporting.", "epidemiology"),
        Module("Clinical tools", "Screening scales, calculators and structured documentation.", "tools"),
        Module("Reference library", "Guidelines, protocols and source/version tracking.", "library"),
        Module("Settings", "Local data, privacy, backup and application settings.", "settings")
    )
    MaterialTheme {
        NavHost(navController = nav, startDestination = "home") {
            composable("home") {
                Scaffold(topBar = { TopAppBar(title = { Text("PsychAssist") }) }) { padding ->
                    LazyColumn(Modifier.padding(padding).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        item { Text("Professional clinical and epidemiology workspace", style = MaterialTheme.typography.bodyLarge) }
                        items(modules) { module ->
                            ElevatedCard(onClick = { nav.navigate(module.route) }, modifier = Modifier.fillMaxWidth()) {
                                Column(Modifier.padding(16.dp)) {
                                    Text(module.title, style = MaterialTheme.typography.titleMedium)
                                    Spacer(Modifier.height(4.dp))
                                    Text(module.detail, style = MaterialTheme.typography.bodyMedium)
                                }
                            }
                        }
                    }
                }
            }
            composable("epidemiology") { ModuleScreen("Mental-health epidemiology", listOf(
                "Surveillance system design and indicator dictionary",
                "Dataset import, validation and data-quality assessment",
                "Descriptive epidemiology by person, place and time",
                "Incidence, prevalence and rate calculations with denominator checks",
                "Outbreak / cluster investigation workspace",
                "Trend analysis and early-warning signal review",
                "Service utilisation, referral and treatment-cascade analysis",
                "Equity and geographic analysis with small-cell suppression",
                "Dashboard, CSV export and surveillance report builder"
            ), nav) }
            composable("treatment") { ModuleScreen("Drug & treatment reference", listOf(
                "Psychotropic drug index", "Treatment pathways", "Clinical guideline library",
                "Monitoring and safety prompts", "Bangladesh formulary verification status"
            ), nav) }
            composable("clinical") { ModuleScreen("Clinical workspace", listOf(
                "Patient registration and longitudinal record", "Psychiatric history and MSE",
                "PHQ-9, GAD-7 and other screening tools", "Risk and safety-plan documentation",
                "Treatment tracking and medication reviews", "Psychotherapy, appointments and referrals",
                "Clinical reports and exports"
            ), nav) }
            composable("tools") { ModuleScreen("Clinical tools", listOf("Screening scales", "Clinical calculators", "Structured assessment templates"), nav) }
            composable("library") { ModuleScreen("Reference library", listOf("WHO guidance", "NICE guidance", "Bangladesh policy and formulary sources"), nav) }
            composable("settings") { ModuleScreen("Settings", listOf("Offline database", "Backup and restore", "Privacy and access controls"), nav) }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ModuleScreen(title: String, sections: List<String>, nav: NavHostController) {
    Scaffold(topBar = {
        TopAppBar(title = { Text(title) }, navigationIcon = {
            TextButton(onClick = { nav.popBackStack() }) { Text("Back") }
        })
    }) { padding ->
        LazyColumn(Modifier.padding(padding).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            items(sections) { section ->
                OutlinedCard(Modifier.fillMaxWidth()) {
                    Text(section, Modifier.padding(16.dp), style = MaterialTheme.typography.bodyLarge)
                }
            }
            item {
                Text("Native alpha: module screens and data workflows are being implemented. Clinical and epidemiological outputs require professional review.", style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}
