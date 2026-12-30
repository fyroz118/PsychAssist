package com.fyroz.psychassist.data

import kotlinx.coroutines.flow.first

suspend fun PsychAssistDao.observeDrugsSnapshotEmpty(): Boolean = observeDrugs().first().isEmpty()
