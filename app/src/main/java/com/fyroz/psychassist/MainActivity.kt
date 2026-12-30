package com.fyroz.psychassist

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.NavHostController
import androidx.navigation.compose.*
import com.fyroz.psychassist.data.*
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val db = PsychAssistDatabase.get(this)
        setContent { PsychAssistApp(db) }
    }
}

private data class Module(val title: String, val detail: String, val route: String)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun PsychAssistApp(db: PsychAssistDatabase) {
    LaunchedEffect(Unit) { ReferenceSeeder.seed(db) }
    val nav = rememberNavController()
    val modules = listOf(
        Module("Clinical workspace", "Structured psychiatric history, MSE and clinical notes.", "clinical"),
        Module("Drug & treatment reference", "Offline medication profiles and treatment pathways.", "treatment"),
        Module("Mental-health epidemiology", "Surveillance data, indicators, validation and descriptive analysis.", "epidemiology"),
        Module("Clinical tools", "Screening scales and structured clinical calculators.", "tools"),
        Module("Reference library", "Guidelines, protocols and source tracking.", "library"),
        Module("Settings & data", "Local-only storage information and privacy reminders.", "settings")
    )
    MaterialTheme {
        NavHost(navController = nav, startDestination = "home") {
            composable("home") {
                Scaffold(topBar = { TopAppBar(title = { Text("PsychAssist") }) }) { padding ->
                    LazyColumn(Modifier.padding(padding).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        item { Text("Clinical reference and mental-health epidemiology", style = MaterialTheme.typography.bodyLarge) }
                        item { Text("Native Android · Offline reference library", style = MaterialTheme.typography.labelMedium) }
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
            composable("treatment") { TreatmentScreen(db, nav) }
            composable("epidemiology") { EpidemiologyScreen(db, nav) }
            composable("clinical") { ClinicalScreen(db, nav) }
            composable("tools") { ToolsScreen(nav) }
            composable("library") { LibraryScreen(nav) }
            composable("settings") { SettingsScreen(nav) }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun Page(title: String, nav: NavHostController, content: @Composable (PaddingValues) -> Unit) {
    Scaffold(topBar = { TopAppBar(title = { Text(title) }, navigationIcon = { TextButton(onClick = { nav.popBackStack() }) { Text("Back") } }) }, content = content)
}

@Composable
private fun TreatmentScreen(db: PsychAssistDatabase, nav: NavHostController) {
    var query by remember { mutableStateOf("") }
    var tab by remember { mutableIntStateOf(0) }
    val drugs by (if (query.isBlank()) db.dao().observeDrugs() else db.dao().searchDrugs(query)).collectAsStateWithLifecycle(initialValue = emptyList())
    val protocols by (if (query.isBlank()) db.dao().observeProtocols() else db.dao().searchProtocols(query)).collectAsStateWithLifecycle(initialValue = emptyList())
    Page("Drug & treatment reference", nav) { padding ->
        Column(Modifier.padding(padding).padding(horizontal = 16.dp)) {
            OutlinedTextField(query, { query = it }, label = { Text("Search medicine or condition") }, modifier = Modifier.fillMaxWidth())
            TabRow(selectedTabIndex = tab) {
                Tab(tab == 0, { tab = 0 }, text = { Text("Medicines") })
                Tab(tab == 1, { tab = 1 }, text = { Text("Treatment") })
            }
            if (tab == 0) {
                LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(drugs) { d ->
                        ElevatedCard(Modifier.fillMaxWidth()) {
                            Column(Modifier.padding(14.dp)) {
                                Text(d.genericName, style = MaterialTheme.typography.titleMedium)
                                Text(d.drugClass, style = MaterialTheme.typography.labelMedium)
                                Text("Indications: " + d.indications)
                                Text("Cautions: " + d.cautions)
                                Text("Monitoring: " + d.monitoring)
                                Text("Local status: " + d.localStatus, style = MaterialTheme.typography.bodySmall)
                                Text("Source: " + d.source + " · reviewed " + d.reviewedOn, style = MaterialTheme.typography.bodySmall)
                            }
                        }
                    }
                }
            } else {
                LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(protocols) { p ->
                        ElevatedCard(Modifier.fillMaxWidth()) {
                            Column(Modifier.padding(14.dp)) {
                                Text(p.condition, style = MaterialTheme.typography.titleMedium)
                                Text("Assessment: " + p.assessment)
                                Text("Principles: " + p.treatmentPrinciples)
                                Text("Monitoring: " + p.monitoring)
                                Text("Escalation: " + p.escalation)
                                Text("Sources: " + p.source, style = MaterialTheme.typography.bodySmall)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun EpidemiologyScreen(db: PsychAssistDatabase, nav: NavHostController) {
    val scope = rememberCoroutineScope()
    val records by db.dao().observeObservations().collectAsStateWithLifecycle(initialValue = emptyList())
    var period by remember { mutableStateOf("") }
    var geography by remember { mutableStateOf("") }
    var age by remember { mutableStateOf("All ages") }
    var sex by remember { mutableStateOf("All") }
    var definition by remember { mutableStateOf("") }
    var count by remember { mutableStateOf("") }
    var denominator by remember { mutableStateOf("") }
    var source by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("") }
    val total = records.sumOf { it.caseCount }
    Page("Mental-health epidemiology", nav) { padding ->
        LazyColumn(Modifier.padding(padding).padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            item {
                Text("Surveillance register", style = MaterialTheme.typography.titleLarge)
                Text("Enter aggregate strata only. Do not enter names, patient IDs, free-text case notes or identifiable line-list data.")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    MetricCard("Strata", records.size.toString(), Modifier.weight(1f))
                    MetricCard("Recorded cases", total.toString(), Modifier.weight(1f))
                }
                MetricCard("Reporting periods", records.map { it.period }.distinct().size.toString(), Modifier.fillMaxWidth())
                Text("Crude rates are calculated per observation below; do not combine denominators across unrelated periods or strata.", style = MaterialTheme.typography.bodySmall)
            }
            item {
                ElevatedCard(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Add aggregate observation", style = MaterialTheme.typography.titleMedium)
                        OutlinedTextField(period, { period = it }, label = { Text("Reporting period (e.g. 2026-W20)") }, modifier = Modifier.fillMaxWidth())
                        OutlinedTextField(geography, { geography = it }, label = { Text("Geography (district/upazila)") }, modifier = Modifier.fillMaxWidth())
                        OutlinedTextField(age, { age = it }, label = { Text("Age group") }, modifier = Modifier.fillMaxWidth())
                        OutlinedTextField(sex, { sex = it }, label = { Text("Sex / category") }, modifier = Modifier.fillMaxWidth())
                        OutlinedTextField(definition, { definition = it }, label = { Text("Case definition / indicator") }, modifier = Modifier.fillMaxWidth())
                        OutlinedTextField(count, { count = it }, label = { Text("Case count") }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), modifier = Modifier.fillMaxWidth())
                        OutlinedTextField(denominator, { denominator = it }, label = { Text("Population denominator (optional)") }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), modifier = Modifier.fillMaxWidth())
                        OutlinedTextField(source, { source = it }, label = { Text("Data source") }, modifier = Modifier.fillMaxWidth())
                        Button(onClick = {
                            val n = count.toIntOrNull()
                            val den = if (denominator.isBlank()) null else denominator.toLongOrNull()
                            status = when {
                                listOf(period, geography, definition, source).any { it.isBlank() } -> "Complete the period, geography, case definition and source."
                                n == null || n < 0 -> "Case count must be a non-negative whole number."
                                denominator.isNotBlank() && (den == null || den <= 0) -> "Denominator must be a positive whole number."
                                den != null && n.toLong() > den -> "Cases exceed denominator. Check definitions and values."
                                else -> ""
                            }
                            if (status.isBlank()) {
                                scope.launch { db.dao().addObservation(EpiObservation(period=period.trim(), geography=geography.trim(), ageGroup=age.trim(), sex=sex.trim(), caseDefinition=definition.trim(), caseCount=n!!, denominator=den, source=source.trim())) }
                                period=""; geography=""; definition=""; count=""; denominator=""; source=""
                                status = "Observation saved locally."
                            }
                        }, modifier = Modifier.fillMaxWidth()) { Text("Save observation") }
                        if (status.isNotBlank()) Text(status, color = if (status.startsWith("Observation")) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.error)
                    }
                }
            }
            item { Text("Descriptive analysis", style = MaterialTheme.typography.titleLarge); Text("Cases by geography", style = MaterialTheme.typography.titleMedium) }
            val byGeo = records.groupBy { it.geography }.mapValues { entry -> entry.value.sumOf { it.caseCount } }.toList().sortedByDescending { it.second }
            items(byGeo) { (geo, n) -> Column(verticalArrangement = Arrangement.spacedBy(3.dp)) { Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) { Text(geo); Text(n.toString()) }; LinearProgressIndicator(progress = { if (total > 0) n.toFloat() / total else 0f }, modifier = Modifier.fillMaxWidth()) } }
            item { Text("Reported cases by period", style = MaterialTheme.typography.titleMedium) }
            val byPeriod = records.groupBy { it.period }.mapValues { entry -> entry.value.sumOf { it.caseCount } }.toList().sortedBy { it.first }
            items(byPeriod) { (periodLabel, n) -> Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) { Text(periodLabel); Text(n.toString()) } }
            item { Text("Recorded observations", style = MaterialTheme.typography.titleLarge) }
            items(records) { item ->
                ElevatedCard(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(12.dp)) {
                        Text(item.period + " · " + item.geography, style = MaterialTheme.typography.titleMedium)
                        Text(item.caseDefinition + " · " + item.ageGroup + " · " + item.sex)
                        Text("Cases: " + item.caseCount + " · denominator: " + (item.denominator?.toString() ?: "not supplied"))
                        item.denominator?.takeIf { it > 0 }?.let { d -> Text("Crude rate: " + "%.1f".format(item.caseCount.toDouble() / d * 100000) + " per 100,000") }
                        Text("Source: " + item.source, style = MaterialTheme.typography.bodySmall)
                        TextButton(onClick = { scope.launch { db.dao().deleteObservation(item.id) } }) { Text("Delete") }
                    }
                }
            }
            item { Text("Surveillance performance quick review", style = MaterialTheme.typography.titleLarge); Text("Enter counts from a defined reporting period. These indicators describe data-system performance, not disease burden.") }
            item { SurveillanceMetric("Reporting completeness", "Reports received / reports expected", "Completeness") }
            item { SurveillanceMetric("Reporting timeliness", "Reports received by deadline / reports expected", "Timeliness") }
            item { Text("Interpretation: per-observation crude rates are not automatically incidence or prevalence. Confirm case definition, period, population at risk and denominator validity. This alpha does not yet perform age standardisation, confidence intervals, epidemic curve modelling or outbreak inference.") }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ClinicalScreen(db: PsychAssistDatabase, nav: NavHostController) {
    val scope = rememberCoroutineScope()
    val notes by db.dao().observeNotes().collectAsStateWithLifecycle(initialValue = emptyList())
    var code by remember { mutableStateOf("") }
    var type by remember { mutableStateOf("Psychiatric history") }
    var date by remember { mutableStateOf("2026-12-30") }
    var content by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("") }
    Page("Clinical workspace", nav) { padding ->
        LazyColumn(Modifier.padding(padding).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            item {
                Text("Clinical note", style = MaterialTheme.typography.titleLarge)
                Text("Use a local patient code, not a name or national identifier, in this alpha. Storage is local to this app installation.")
                OutlinedTextField(code, { code=it }, label={ Text("Local patient code") }, modifier=Modifier.fillMaxWidth())
                var expanded by remember { mutableStateOf(false) }
                ExposedDropdownMenuBox(expanded=expanded, onExpandedChange={ expanded=!expanded }) {
                    OutlinedTextField(type, {}, readOnly=true, label={ Text("Note type") }, trailingIcon={ ExposedDropdownMenuDefaults.TrailingIcon(expanded) }, modifier=Modifier.menuAnchor().fillMaxWidth())
                    ExposedDropdownMenu(expanded=expanded, onDismissRequest={ expanded=false }) {
                        listOf("Psychiatric history","Mental status examination","Risk and safety review","Medication review","Psychotherapy session","Follow-up").forEach { option ->
                            DropdownMenuItem(text={ Text(option) }, onClick={ type=option; expanded=false })
                        }
                    }
                }
                OutlinedTextField(date, { date=it }, label={ Text("Date (YYYY-MM-DD)") }, modifier=Modifier.fillMaxWidth())
                OutlinedTextField(content, { content=it }, label={ Text("Clinical note") }, minLines=5, modifier=Modifier.fillMaxWidth())
                Button(onClick={
                    status = when { code.isBlank() -> "Enter a local patient code."; content.isBlank() -> "Enter note content."; !date.matches(Regex("\\d{4}-\\d{2}-\\d{2}")) -> "Use YYYY-MM-DD."; else -> "" }
                    if (status.isBlank()) {
                        scope.launch { db.dao().addClinicalNote(ClinicalNote(patientCode=code.trim(),noteType=type,noteDate=date,content=content)) }
                        content=""; status="Note saved locally."
                    }
                }, modifier=Modifier.fillMaxWidth()) { Text("Save note") }
                if (status.isNotBlank()) Text(status)
            }
            item { Text("Recent notes", style = MaterialTheme.typography.titleLarge) }
            items(notes) { n ->
                ElevatedCard(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(12.dp)) {
                        Text(n.noteType + " · " + n.noteDate, style=MaterialTheme.typography.titleMedium)
                        Text("Patient code: " + n.patientCode)
                        Text(n.content)
                    }
                }
            }
        }
    }
}

@Composable
private fun MetricCard(label: String, value: String, modifier: Modifier = Modifier) {
    ElevatedCard(modifier) { Column(Modifier.padding(12.dp)) { Text(label, style=MaterialTheme.typography.labelMedium); Text(value, style=MaterialTheme.typography.titleMedium) } }
}

@Composable
private fun ToolsScreen(nav: NavHostController) {
    Page("Clinical tools", nav) { padding ->
        var phq by remember { mutableStateOf(List(9) { 0 }) }
        var gad by remember { mutableStateOf(List(7) { 0 }) }
        LazyColumn(Modifier.padding(padding).padding(16.dp), verticalArrangement=Arrangement.spacedBy(10.dp)) {
            item { Text("PHQ-9", style=MaterialTheme.typography.titleLarge); Text("Select symptom frequency over the previous two weeks. This is a screening aid, not a diagnosis.") }
            items(9) { index ->
                val labels = listOf("Little interest or pleasure","Feeling down, depressed or hopeless","Sleep difficulty or excess","Tired or little energy","Poor appetite or overeating","Feeling bad about yourself","Trouble concentrating","Moving/speaking slowly or being unusually restless","Thoughts of self-harm or being better off dead")
                Column {
                    Text((index+1).toString()+". "+labels[index])
                    ScoreSelector(phq[index]) { value -> phq = phq.toMutableList().also { it[index]=value } }
                }
            }
            item {
                val total=phq.sum()
                Text("PHQ-9 score: $total / 27 · " + when { total<5 -> "Minimal"; total<10 -> "Mild"; total<15 -> "Moderate"; total<20 -> "Moderately severe"; else -> "Severe" }, style=MaterialTheme.typography.titleMedium)
                if (phq[8] > 0) Text("Any positive response to item 9 requires direct, timely clinical assessment. Do not infer risk from the total score.", color=MaterialTheme.colorScheme.error)
            }
            item { Divider(); Text("GAD-7", style=MaterialTheme.typography.titleLarge); Text("Anxiety symptom screening over the previous two weeks.") }
            items(7) { index ->
                val labels=listOf("Feeling nervous, anxious or on edge","Unable to stop or control worrying","Worrying too much about different things","Trouble relaxing","Being so restless it is hard to sit still","Becoming easily annoyed or irritable","Feeling afraid as if something awful might happen")
                Column { Text((index+1).toString()+". "+labels[index]); ScoreSelector(gad[index]) { value -> gad=gad.toMutableList().also { it[index]=value } } }
            }
            item {
                val total=gad.sum()
                Text("GAD-7 score: $total / 21 · " + when { total<5 -> "Minimal"; total<10 -> "Mild"; total<15 -> "Moderate"; else -> "Severe" }, style=MaterialTheme.typography.titleMedium)
            }
            item { Text("Screening thresholds and interpretation must be considered alongside clinical assessment, language validation and local context.") }
        }
    }
}

@Composable
private fun ScoreSelector(value: Int, onChange: (Int)->Unit) {
    Row(horizontalArrangement=Arrangement.spacedBy(4.dp)) {
        listOf("0","1","2","3").forEachIndexed { index, label ->
            FilterChip(selected=value==index, onClick={onChange(index)}, label={Text(label)})
        }
    }
}

@Composable
private fun LibraryScreen(nav: NavHostController) {
    Page("Reference library", nav) { padding ->
        LazyColumn(Modifier.padding(padding).padding(16.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
            item { Text("Core references", style=MaterialTheme.typography.titleLarge) }
            item { ReferenceCard("WHO mhGAP Intervention Guide, 3rd edition (2023)", "Global evidence-based guidance for priority mental, neurological and substance-use conditions.") }
            item { ReferenceCard("NICE NG222 — Depression in adults (2022; reviewed 2026)", "Assessment, management and relapse prevention. Apply local context.") }
            item { ReferenceCard("NICE CG178 — Psychosis and schizophrenia in adults", "Assessment and management of psychosis and schizophrenia.") }
            item { ReferenceCard("NICE CG185 — Bipolar disorder", "Recognition, assessment and management; check current safety updates.") }
            item { ReferenceCard("Bangladesh National Mental Health Strategic Plan 2020–2030", "National policy context and essential-medicine planning reference.") }
            item { ReferenceCard("Bangladesh National Formulary 2019", "Historical official formulary reference; verify current DGDA product information before clinical use.") }
            item { Text("The library currently stores source metadata in the app interface. Full-text document storage and automatic source updates are not yet implemented.") }
        }
    }
}

@Composable
private fun ReferenceCard(title: String, description: String) {
    ElevatedCard(Modifier.fillMaxWidth()) { Column(Modifier.padding(14.dp)) { Text(title,style=MaterialTheme.typography.titleMedium); Text(description) } }
}

@Composable
private fun SettingsScreen(nav: NavHostController) {
    Page("Settings & data", nav) { padding ->
        Column(Modifier.padding(padding).padding(16.dp), verticalArrangement=Arrangement.spacedBy(10.dp)) {
            Text("Local-first alpha", style=MaterialTheme.typography.titleLarge)
            Text("Reference and demonstration records are stored in the app's private Room database on this device.")
            Text("No account, cloud sync or remote AI service is configured.")
            Text("Do not store identifiable patient information in this alpha. It has not undergone a security or clinical validation review.")
            Text("Backup, restore, encryption-at-rest configuration, role-based access, audit export and data deletion controls remain to be implemented before real clinical deployment.")
        }
    }
}

@Composable
private fun SurveillanceMetric(title: String, formula: String, label: String) {
    var numerator by remember { mutableStateOf("") }
    var denominator by remember { mutableStateOf("") }
    val n = numerator.toDoubleOrNull()
    val d = denominator.toDoubleOrNull()
    val result = if (n != null && d != null && d > 0 && n >= 0 && n <= d) n / d * 100 else null
    ElevatedCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium)
            Text(formula, style = MaterialTheme.typography.bodySmall)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(numerator, { numerator=it }, label={Text("Numerator")}, keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number), modifier=Modifier.weight(1f))
                OutlinedTextField(denominator, { denominator=it }, label={Text("Denominator")}, keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number), modifier=Modifier.weight(1f))
            }
            Text(result?.let { "$label: %.1f%%".format(it) } ?: "Enter valid values; numerator must not exceed denominator.")
        }
    }
}