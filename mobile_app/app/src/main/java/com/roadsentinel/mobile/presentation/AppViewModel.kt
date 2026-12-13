package com.roadsentinel.mobile.presentation

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.roadsentinel.mobile.data.LocalDatabase
import com.roadsentinel.mobile.data.BackendRepository
import com.roadsentinel.mobile.domain.Advisory
import com.roadsentinel.mobile.domain.AppState
import com.roadsentinel.mobile.domain.Coverage
import com.roadsentinel.mobile.domain.CoverageState
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class AppViewModel(application: Application) : AndroidViewModel(application) {
    private val database = LocalDatabase.create(application)
    private val backend = BackendRepository(database)
    private val _state = MutableStateFlow(AppState())
    val state: StateFlow<AppState> = _state.asStateFlow()

    init {
        viewModelScope.launch { _state.value = _state.value.copy(advisories = backend.cachedAdvisories(System.currentTimeMillis() / 1000)) }
    }

    fun completeOnboarding() { _state.value = _state.value.copy(onboarded = true) }
    fun toggleDriving() { _state.value = _state.value.copy(drivingMode = !_state.value.drivingMode) }
    fun toggleSimulation() { _state.value = _state.value.copy(simulationMode = !_state.value.simulationMode, connection = if (_state.value.simulationMode) "Backend not connected" else "Local simulation") }
    fun select(advisory: Advisory) { _state.value = _state.value.copy(selectedAdvisory = advisory) }
    fun clearSelected() { _state.value = _state.value.copy(selectedAdvisory = null) }
    fun clearCache() { viewModelScope.launch { database.advisories().clear(); _state.value = _state.value.copy(advisories = emptyList(), coverage = Coverage(CoverageState.UNKNOWN, 0)) } }
    fun syncRegion(regionId: String = "chennai") {
        viewModelScope.launch {
            backend.syncRegion(regionId).onSuccess { coverage ->
                _state.value = _state.value.copy(coverage = coverage, connection = "Backend synchronized", advisories = backend.cachedAdvisories(System.currentTimeMillis() / 1000))
            }.onFailure { _state.value = _state.value.copy(coverage = Coverage(CoverageState.UNAVAILABLE, System.currentTimeMillis() / 1000), connection = "Backend unavailable") }
        }
    }
}
