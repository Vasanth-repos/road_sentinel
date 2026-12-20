package com.roadsentinel.mobile.presentation

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import org.json.JSONObject

@Composable
internal fun CrashHistory() {
    val context = LocalContext.current
    val report = remember(context) {
        JSONObject(context.assets.open("accident-history.json").bufferedReader().use { it.readText() })
    }
    var expanded by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxWidth().padding(vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Regional crash history", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Text("Historical areas only. No live alerts or route matches.", style = MaterialTheme.typography.bodySmall)
        Text(report.getString("sitePeriod"), style = MaterialTheme.typography.labelLarge)
        val sites = report.getJSONArray("sites")
        repeat(sites.length()) { index ->
            val site = sites.getJSONObject(index)
            Card(Modifier.fillMaxWidth(), colors = CardDefaults.cardColors(containerColor = Color.White)) {
                Column(Modifier.padding(12.dp)) {
                    Text(site.getString("name"), fontWeight = FontWeight.SemiBold)
                    Text("${site.getString("code")} · ${site.getInt("deaths")} reported fatalities")
                }
            }
        }
        Text("MoRTH · Appendix I, p. 14", style = MaterialTheme.typography.bodySmall)
        TextButton(onClick = { expanded = !expanded }) {
            Text(if (expanded) "Hide district totals" else "View district totals")
        }
        if (expanded) {
            Text(report.getString("districtPeriod"), fontWeight = FontWeight.Bold)
            val districts = report.getJSONArray("districts")
            repeat(districts.length()) { index ->
                val item = districts.getJSONObject(index)
                Text("${item.getString("name")} · ${item.getInt("crashes")} crashes · ${item.getInt("deaths")} deaths")
            }
            Text("Tamil Nadu road accident analysis · All roads, p. 13", style = MaterialTheme.typography.bodySmall)
        }
    }
}
