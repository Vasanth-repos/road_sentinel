package com.roadsentinel.mobile.presentation

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import org.json.JSONObject

private val CardBorder = BorderStroke(1.dp, Color(0xFFD8E3EE))
private val BadgePurple = Color(0xFF573B91)
private val MutedText = Color(0xFF51657D)

@Composable
internal fun CrashHistory() {
    val context = LocalContext.current
    val report = remember(context) {
        JSONObject(context.assets.open("accident-history.json").bufferedReader().use { it.readText() })
    }
    var expanded by remember { mutableStateOf(false) }
    Column(
        Modifier.fillMaxWidth().padding(vertical = 12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text("Regional crash history", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
            Text(
                "Published historical areas · ${report.getString("sitePeriod")}",
                style = MaterialTheme.typography.bodySmall,
                color = MutedText,
            )
        }
        val sites = report.getJSONArray("sites")
        repeat(sites.length()) { index ->
            val site = sites.getJSONObject(index)
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(14.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = CardBorder,
            ) {
                Row(
                    Modifier.fillMaxWidth().padding(14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    Surface(
                        color = BadgePurple,
                        shape = RoundedCornerShape(10.dp),
                    ) {
                        Text(
                            site.getString("code"),
                            Modifier.padding(horizontal = 10.dp, vertical = 6.dp),
                            color = Color.White,
                            style = MaterialTheme.typography.labelMedium,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text(site.getString("name"), fontWeight = FontWeight.SemiBold)
                        Text(
                            "${site.getInt("deaths")} reported fatalities · ${site.getString("area")}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MutedText,
                        )
                    }
                }
            }
        }
        OutlinedButton(
            onClick = { expanded = !expanded },
            modifier = Modifier.fillMaxWidth().height(46.dp),
            shape = RoundedCornerShape(12.dp),
            border = CardBorder,
        ) {
            Text(
                if (expanded) "Hide district totals" else "View district totals",
                fontWeight = FontWeight.SemiBold,
            )
        }
        if (expanded) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(14.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = CardBorder,
            ) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text(report.getString("districtPeriod"), fontWeight = FontWeight.Bold)
                    val districts = report.getJSONArray("districts")
                    for (rowStart in 0 until districts.length() step 2) {
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            for (offset in 0..1) {
                                val i = rowStart + offset
                                if (i < districts.length()) {
                                    val item = districts.getJSONObject(i)
                                    Column(
                                        Modifier
                                            .weight(1f)
                                            .background(Color(0xFFF3F6FB), RoundedCornerShape(10.dp))
                                            .padding(10.dp),
                                        verticalArrangement = Arrangement.spacedBy(2.dp),
                                    ) {
                                        Text(
                                            item.getString("name"),
                                            style = MaterialTheme.typography.labelMedium,
                                            fontWeight = FontWeight.Bold,
                                        )
                                        Text(
                                            "${item.getInt("crashes")} crashes",
                                            style = MaterialTheme.typography.bodySmall,
                                        )
                                        Text(
                                            "${item.getInt("deaths")} deaths",
                                            style = MaterialTheme.typography.bodySmall,
                                            color = Color(0xFF9C3211),
                                            fontWeight = FontWeight.SemiBold,
                                        )
                                    }
                                } else {
                                    Spacer(Modifier.weight(1f))
                                }
                            }
                        }
                    }
                    Text(
                        "Tamil Nadu road accident analysis · All roads, p. 13",
                        style = MaterialTheme.typography.labelSmall,
                        color = MutedText,
                    )
                }
            }
        }
        Text(
            "Source: MoRTH Appendix I, p. 14 · Historical archive, not live alerts.",
            style = MaterialTheme.typography.labelSmall,
            color = MutedText,
        )
    }
}
