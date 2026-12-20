package com.roadsentinel.mobile.presentation

import android.content.Context
import com.roadsentinel.mobile.domain.ChennaiMapProjection
import com.roadsentinel.mobile.domain.DemoRoute
import com.roadsentinel.mobile.domain.DeviceLocation
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.nativeCanvas
import android.graphics.Bitmap
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.DataInputStream
import kotlin.math.min

private class Feature(val name: String, val rings: Array<FloatArray>, val bounds: RectF)
private typealias Layers = List<List<Feature>>

private object Chennai {
    private var cache: Layers? = null

    @Synchronized
    fun load(context: Context): Layers {
        cache?.let { return it }
        return DataInputStream(context.assets.open("chennai_map.bin").buffered(65536)).use { input ->
            List(19) {
                List(input.readInt()) {
                    val label = ByteArray(input.readUnsignedShort())
                    input.readFully(label)
                    var left = Float.MAX_VALUE
                    var top = Float.MAX_VALUE
                    var right = -Float.MAX_VALUE
                    var bottom = -Float.MAX_VALUE
                    val rings = Array(input.readInt()) {
                        val points = FloatArray(input.readInt() * 2)
                        for (i in points.indices step 2) {
                            val x = input.readInt().toFloat()
                            val y = input.readInt().toFloat()
                            points[i] = x
                            points[i+1] = y
                            left = minOf(left,x)
                            top = minOf(top,y)
                            right = maxOf(right,x)
                            bottom = maxOf(bottom,y)
                        }
                        points
                    }
                    Feature(if (label.isEmpty()) "" else label.decodeToString(), rings, RectF(left,top,right,bottom))
                }
            }
        }.also { cache = it }
    }
}

private val palette = intArrayOf(
    0xfff6f4ed.toInt(), 0xffe8e8e5.toInt(), 0xffe0dae4.toInt(), 0xfff4e0dc.toInt(),
    0xfff4ebd5.toInt(), 0xffbadfae.toInt(), 0xffffeab1.toInt(), 0xff9dd5eb.toInt(),
    0xff8acbe4.toInt(), 0xff9894a0.toInt(), 0xffffffff.toInt(), 0xffffffff.toInt(),
    0xffffd36e.toInt(), 0xffffa560.toInt(), 0xffeb776a.toInt()
)
private val widths = floatArrayOf(2.5f,1f,1.2f,1.7f,2.2f,2.8f,3.4f)

private fun Canvas.renderMap(data: Layers, center: Offset, zoom: Float, density: Float) {
    drawColor(0xffb1ddea.toInt())
    val scale = min(width / 17200f, height / 10500f) * zoom
    val dx = width / 2f - center.x * scale
    val dy = height / 2f - center.y * scale
    val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    val path = Path()
    val view = RectF(-dx / scale, -dy / scale, (width-dx)/scale, (height-dy)/scale)
    val labels = mutableListOf<RectF>()
    val names = mutableSetOf<String>()
    fun visible(b: RectF) = b.left <= view.right && b.right >= view.left && b.top <= view.bottom && b.bottom >= view.top
    for (layer in palette.indices) {
        if (layer == 10 && zoom < 1.65f) continue
        paint.color = palette[layer]
        paint.style = if (layer < 8) Paint.Style.FILL else Paint.Style.STROKE
        if (layer >= 8) paint.strokeWidth = density * widths[layer-8] * min(2f, .72f + zoom * .12f)
        paint.strokeCap = Paint.Cap.ROUND
        for (feature in data[layer]) {
            if (!visible(feature.bounds)) continue
            path.rewind()
            path.fillType = Path.FillType.EVEN_ODD
            for (points in feature.rings) {
                path.moveTo(dx + points[0]*scale, dy + points[1]*scale)
                for (i in 2 until points.size step 2) path.lineTo(dx + points[i]*scale, dy + points[i+1]*scale)
                if (layer < 8) path.close()
            }
            drawPath(path, paint)
        }
    }
    paint.textAlign = Paint.Align.CENTER
    for (layer in listOf(15,16,17,18,14,13,12,11,10)) {
        if (layer == 18 && zoom < 2 || layer < 15 && zoom < 3 || layer == 10 && zoom < 12) continue
        paint.isFakeBoldText = layer >= 15
        paint.textSize = density * when(layer) { 15 -> 17f; 16,17 -> 12f; else -> 10f }
        for (feature in data[layer]) {
            if (!visible(feature.bounds) || feature.name.isBlank() || feature.name in names) continue
            val points = feature.rings[0]
            val i = points.size / 4 * 2
            val x = dx + points[i]*scale
            val y = dy + points[i+1]*scale
            val half = paint.measureText(feature.name)/2 + density*5
            val rect = RectF(x-half,y-paint.textSize,x+half,y+6*density)
            if (rect.left < 0 || rect.right > width || rect.top < 0 || rect.bottom > height ||
                labels.any { RectF.intersects(it,rect) }) continue
            labels.add(rect)
            names.add(feature.name)
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = 3*density
            paint.color = android.graphics.Color.WHITE
            drawText(feature.name,x,y,paint)
            paint.style = Paint.Style.FILL
            paint.color = if (layer >= 15) 0xff243c55.toInt() else 0xff525c70.toInt()
            drawText(feature.name,x,y,paint)
        }
    }
}

private fun Canvas.drawUserLocation(location: DeviceLocation, dx: Float, dy: Float, scale: Float, density: Float) {
    if (!ChennaiMapProjection.isInsideMap(location.latitude, location.longitude)) return
    val (mx, my) = ChennaiMapProjection.toMapCoords(location.latitude, location.longitude)
    val cx = dx + mx * scale
    val cy = dy + my * scale
    val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    val haloRadius = (location.accuracyMeters.coerceIn(10f, 150f) * scale).coerceIn(14f * density, 48f * density)
    paint.style = Paint.Style.FILL
    paint.color = 0x331565c0
    drawCircle(cx, cy, haloRadius, paint)
    paint.color = android.graphics.Color.WHITE
    drawCircle(cx, cy, 9.5f * density, paint)
    paint.color = 0xff1565c0.toInt()
    drawCircle(cx, cy, 7f * density, paint)
}

@Composable
fun OfflineChennaiMap(
    modifier: Modifier = Modifier,
    interactive: Boolean = false,
    route: DemoRoute? = null,
    progress: Int = 0,
    showDemo: Boolean = false,
    userLocation: DeviceLocation? = null,
    recenterSignal: Int = 0,
) {
    val context = LocalContext.current.applicationContext
    val data = produceState<Layers?>(null, context) {
        value = withContext(Dispatchers.Default) {
            try { Chennai.load(context) } catch (_: java.io.IOException) { emptyList() }
        }
    }.value
    if (data.isNullOrEmpty()) {
        Box(modifier, contentAlignment = Alignment.Center) {
            Text(if (data == null) "Loading Chennai roads..." else "Offline map unavailable")
        }
        return
    }
    var zoom by remember { mutableFloatStateOf(1f) }
    var center by remember { mutableStateOf(Offset.Zero) }
    var autoCentered by remember { mutableStateOf(false) }
    var lastRecenter by remember { mutableIntStateOf(recenterSignal) }
    LaunchedEffect(userLocation, recenterSignal) {
        val loc = userLocation ?: return@LaunchedEffect
        val requested = recenterSignal != lastRecenter
        lastRecenter = recenterSignal
        if (route == null && ChennaiMapProjection.isInsideMap(loc.latitude, loc.longitude) && (!autoCentered || requested)) {
            val (mx, my) = ChennaiMapProjection.toMapCoords(loc.latitude, loc.longitude)
            center = Offset(mx.coerceIn(-14000f, 7000f), my.coerceIn(-14000f, 18500f))
            zoom = maxOf(zoom, 4.5f)
            autoCentered = true
        }
    }
    Box(modifier.clipToBounds()) {
        val gestures = if (!interactive) Modifier else Modifier.pointerInput(Unit) {
            detectTransformGestures { anchor, pan, factor, _ ->
                val next = (zoom * factor).coerceIn(.65f, 32f)
                val scale = min(size.width / 17200f, size.height / 10500f)
                val offset = anchor - Offset(size.width/2f,size.height/2f)
                val target = center + offset / (scale * zoom) - (offset + pan) / (scale * next)
                center = Offset(target.x.coerceIn(-14000f,7000f),target.y.coerceIn(-14000f,18500f))
                zoom = next
            }
        }
        var viewport by remember { mutableStateOf(IntSize.Zero) }
        val density = LocalDensity.current.density
        val bitmap = remember(viewport) {
            if (viewport.width > 0 && viewport.height > 0)
                Bitmap.createBitmap(viewport.width, viewport.height, Bitmap.Config.ARGB_8888)
            else null
        }
        Canvas(Modifier.fillMaxSize().onSizeChanged { viewport = it }.then(gestures)) {
            if (bitmap != null) {
                val canvas = Canvas(bitmap)
                if (route == null) {
                    canvas.renderMap(data, center, zoom, density)
                    if (userLocation != null) {
                        val scale = min(size.width / 17200f, size.height / 10500f) * zoom
                        val dx = size.width / 2f - center.x * scale
                        val dy = size.height / 2f - center.y * scale
                        canvas.drawUserLocation(userLocation, dx, dy, scale, density)
                    }
                } else {
                    val left = route.points.minOf { it.x }
                    val top = route.points.minOf { it.y }
                    val right = route.points.maxOf { it.x }
                    val bottom = route.points.maxOf { it.y }
                    val mid = Offset((left + right)/2, (top + bottom)/2)
                    val fit = min(size.width/(right-left+1),size.height/(bottom-top+1)) * .72f
                    val base = min(size.width/17200f,size.height/10500f)
                    canvas.renderMap(data, mid, fit/base, density)
                    canvas.drawRoute(route, progress, size.width/2-mid.x*fit, size.height/2-mid.y*fit, fit, density, showDemo)
                    if (userLocation != null) {
                        canvas.drawUserLocation(userLocation, size.width/2-mid.x*fit, size.height/2-mid.y*fit, fit, density)
                    }
                }
                drawContext.canvas.nativeCanvas.drawBitmap(bitmap, 0f, 0f, null)
            }
        }
        if (interactive) {
            Column(Modifier.align(Alignment.TopEnd).padding(8.dp), horizontalAlignment = Alignment.End) {
                FilledTonalButton(contentPadding = PaddingValues(horizontal = 8.dp), onClick = { zoom = minOf(32f, zoom*1.6f) }) { Text("+ Zoom") }
                FilledTonalButton(contentPadding = PaddingValues(horizontal = 8.dp), onClick = { zoom = maxOf(.65f, zoom/1.6f) }) { Text("− Zoom") }
                FilledTonalButton(contentPadding = PaddingValues(horizontal = 8.dp), onClick = { center = Offset.Zero; zoom = 1f }) { Text("Reset") }
            }
        }
        Surface(Modifier.align(Alignment.BottomStart)) {
            Text("© OpenStreetMap contributors · ODbL", Modifier.padding(horizontal = 5.dp), style = MaterialTheme.typography.labelSmall)
        }
    }
}
