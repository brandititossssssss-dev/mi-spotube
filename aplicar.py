#!/usr/bin/env python3
"""Aplica nuestros cambios a Spotube. Uso: python3 aplicar.py <carpeta de spotube>
Los cambios se publican bajo AGPL-3.0-or-later, igual que Spotube."""
import pathlib, sys

APP = pathlib.Path(sys.argv[1])
SRC = APP / "composeApp/src"
PKG = "kotlin/org/spotube/spotube/modules/shell"

ESTETICA = r'''
package org.spotube.spotube.modules.shell

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.Canvas as crearLienzo
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import coil3.PlatformContext
import coil3.SingletonImageLoader
import coil3.compose.LocalPlatformContext
import coil3.compose.asPainter
import coil3.request.ImageRequest
import coil3.request.SuccessResult
import coil3.request.CachePolicy
import androidx.compose.ui.draw.drawBehind
import kotlin.math.cos
import com.composeunstyled.Text
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.longPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import org.koin.compose.koinInject
import org.spotube.millennium.theme.MillenniumTheme
import org.spotube.spotube.core.audioplayer.AudioPlayerInterface
import org.spotube.spotube.core.audioplayer.PlayerState
import org.spotube.spotube.core.audioplayer.QueueEntry
import org.spotube.spotube.core.audioplayer.crossfade.NowPlayingDisplay
import org.spotube.spotube.core.db.Database
import kotlin.math.PI
import kotlin.math.sin
import kotlin.math.pow
import kotlin.time.TimeSource

internal expect fun ImageRequest.Builder.sinBitmapDeHardware(): ImageRequest.Builder

private val COLORES = listOf(
    Color(0xFF6D3A8C), Color(0xFF12608F), Color(0xFF9C4A14),
    Color(0xFF1E7048), Color(0xFF9B2747), Color(0xFF3A3F4B)
)
private val ORO = Color(0xFFFFD27A)

internal data class Ajustes(
    val fondoPortada: Boolean = true,
    val color: Int = 0,
    val intensidad: Int = 2,
    val estilo: Int = 1,
    val reloj: Boolean = true,
    val tipoReloj: Int = 0,
    val horas: Int = 3,
    val arenaPortada: Boolean = true,
    val velocidad: Int = 2,
    val particulas: Int = 0,
    val ondas: Boolean = true,
    val brazo: Boolean = true,
    val difuso: Boolean = false,
    val karaoke: Boolean = true,
    val transiciones: Boolean = true,
    val gestos: Boolean = true,
    val dormir: Boolean = false,
    val ahorro: Boolean = false,
    val orden: String = "amprb",
    val ocultos: String = "",
    val tamano: Int = 1
) {
    fun guardar() = listOf(
        "fp" to fondoPortada, "co" to color, "in" to intensidad, "es" to estilo, "re" to reloj,
        "tr" to tipoReloj, "ho" to horas, "ap" to arenaPortada, "ve" to velocidad, "pa" to particulas,
        "on" to ondas, "br" to brazo, "di" to difuso, "ka" to karaoke, "tt" to transiciones,
        "ge" to gestos, "do" to dormir, "ah" to ahorro, "or" to orden, "oc" to ocultos, "ta" to tamano
    ).joinToString(";") { "${it.first}=${it.second}" }

    companion object {
        fun leer(texto: String?): Ajustes {
            val m = texto.orEmpty().split(";").filter { "=" in it }
                .associate { it.substringBefore("=") to it.substringAfter("=") }
            val d = Ajustes()
            fun b(k: String, v: Boolean) = m[k]?.toBooleanStrictOrNull() ?: v
            fun n(k: String, v: Int, r: IntRange) = (m[k]?.toIntOrNull() ?: v).coerceIn(r.first, r.last)
            val orden = m["or"]?.takeIf { it.toList().sorted() == d.orden.toList().sorted() } ?: d.orden
            return Ajustes(
                b("fp", d.fondoPortada), n("co", d.color, 0..5), n("in", d.intensidad, 1..3),
                n("es", d.estilo, 0..4), b("re", d.reloj), n("tr", d.tipoReloj, 0..4),
                n("ho", d.horas, 1..12), b("ap", d.arenaPortada), n("ve", d.velocidad, 1..3),
                n("pa", d.particulas, 0..4), b("on", d.ondas), b("br", d.brazo), b("di", d.difuso),
                b("ka", d.karaoke), b("tt", d.transiciones), b("ge", d.gestos), b("do", d.dormir),
                b("ah", d.ahorro), orden, m["oc"] ?: "", n("ta", d.tamano, 1..3)
            )
        }
    }
}

internal val PERFILES = listOf(
    "Noche" to Ajustes(intensidad = 1, particulas = 3, velocidad = 1, dormir = true, tipoReloj = 2),
    "Fiesta" to Ajustes(intensidad = 3, estilo = 4, particulas = 4, velocidad = 3, tipoReloj = 1),
    "Estudio" to Ajustes(intensidad = 1, estilo = 0, ondas = false, karaoke = false, horas = 2, tipoReloj = 3)
)

/** Estado compartido: el reloj sigue contando aunque cierres el reproductor grande. */
internal object Estetica {
    private val claveAjustes = stringPreferencesKey("estetica_ajustes")
    private val claveTiempo = longPreferencesKey("estetica_reloj_ms")
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    private var db: Database? = null
    private var iniciado = false

    var ajustes by mutableStateOf(Ajustes())
        private set
    var transcurrido by mutableLongStateOf(0L)
        private set
    var vueltas by mutableIntStateOf(0)
        private set
    var colorPortada by mutableStateOf(COLORES[0])
    var modoCoche by mutableStateOf(false)
    var tarjeta by mutableStateOf(false)
    var escuchado by mutableLongStateOf(0L)
        private set
    var artistas by mutableStateOf(mapOf<String, Long>())
        private set
    var perfiles by mutableStateOf(mapOf<Int, String>())
        private set
    private val claveTotal = longPreferencesKey("estetica_total_ms")
    private val claveArtistas = stringPreferencesKey("estetica_artistas")
    private fun clavePerfil(i: Int) = stringPreferencesKey("estetica_perfil_$i")

    fun guardarPerfil(i: Int) {
        val texto = ajustes.guardar()
        perfiles = perfiles + (i to texto)
        scope.launch { db?.settingsDataStore?.edit { it[clavePerfil(i)] = texto } }
    }

    fun usarPerfil(i: Int) {
        cambiar(perfiles[i]?.let { Ajustes.leer(it) }
            ?: PERFILES[i].second.copy(orden = ajustes.orden, ocultos = ajustes.ocultos, tamano = ajustes.tamano))
    }

    val totalMs: Long get() = ajustes.horas * 3_600_000L

    fun iniciar(database: Database, player: AudioPlayerInterface, sonandoAhora: NowPlayingDisplay) {
        if (iniciado) return
        iniciado = true
        db = database
        scope.launch {
            val datos = database.settingsDataStore.data.first()
            ajustes = Ajustes.leer(datos[claveAjustes])
            transcurrido = datos[claveTiempo] ?: 0L
            escuchado = datos[claveTotal] ?: 0L
            artistas = datos[claveArtistas].orEmpty().lines().filter { "\t" in it }
                .associate { it.substringBefore("\t") to (it.substringAfter("\t").toLongOrNull() ?: 0L) }
            perfiles = PERFILES.indices.mapNotNull { i -> datos[clavePerfil(i)]?.let { i to it } }.toMap()
            var marca = TimeSource.Monotonic.markNow()
            var sinGuardar = 0
            while (true) {
                delay(1000)
                val paso = marca.elapsedNow().inWholeMilliseconds
                marca = TimeSource.Monotonic.markNow()
                if (player.playerStateFlow.value != PlayerState.PLAYING) continue
                escuchado += paso
                val artista = when (val entrada = sonandoAhora.entry.value) {
                    is QueueEntry.StreamingTrack -> entrada.track.artists.firstOrNull()?.name
                    is QueueEntry.LocalTrack -> entrada.artists.firstOrNull()
                    else -> null
                }
                if (artista != null) artistas = artistas + (artista to ((artistas[artista] ?: 0L) + paso))
                if (transcurrido + paso >= totalMs) {
                    transcurrido = 0L
                    vueltas++
                    if (ajustes.dormir) launch(Dispatchers.Main) { player.pause() }
                } else {
                    transcurrido += paso
                }
                if (++sinGuardar >= 10) {
                    sinGuardar = 0
                    database.settingsDataStore.edit {
                        it[claveTiempo] = transcurrido
                        it[claveTotal] = escuchado
                        it[claveArtistas] = artistas.entries.sortedByDescending { e -> e.value }.take(100)
                            .joinToString("\n") { e -> "${e.key}\t${e.value}" }
                    }
                }
            }
        }
    }

    fun cambiar(nuevo: Ajustes) {
        ajustes = nuevo
        scope.launch { db?.settingsDataStore?.edit { it[claveAjustes] = nuevo.guardar() } }
    }

    fun casiVaciar() { transcurrido = (totalMs - 8_000L).coerceAtLeast(0L) }
    fun reiniciar() { transcurrido = 0L }
}

private suspend fun colorDe(context: PlatformContext, model: Any): Color? = runCatching {
    val request = ImageRequest.Builder(context).data(model).size(64).memoryCachePolicy(CachePolicy.DISABLED).sinBitmapDeHardware().build()
    val result = SingletonImageLoader.get(context).execute(request) as? SuccessResult
        ?: return@runCatching null
    val painter: Painter = result.image.asPainter(context)
    val lado = 32
    val bitmap = ImageBitmap(lado, lado)
    CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, crearLienzo(bitmap), Size(32f, 32f)) {
        with(painter) { draw(size) }
    }
    val pixeles = IntArray(lado * lado)
    bitmap.readPixels(pixeles)
    var r = 0f
    var g = 0f
    var b = 0f
    var total = 0f
    for (p in pixeles) {
        val pr = ((p shr 16) and 255) / 255f
        val pg = ((p shr 8) and 255) / 255f
        val pb = (p and 255) / 255f
        val max = maxOf(pr, pg, pb)
        val saturacion = if (max == 0f) 0f else (max - minOf(pr, pg, pb)) / max
        // Los colores vivos pesan más que grises y negros
        val peso = saturacion * saturacion * max + 0.03f
        r += pr * peso
        g += pg * peso
        b += pb * peso
        total += peso
    }
    Color(r / total, g / total, b / total)
}.getOrNull()

@Composable
internal fun Modifier.fondoPortada(model: Any?, sonando: Boolean): Modifier {
    val context = LocalPlatformContext.current
    LaunchedEffect(model) {
        if (model != null) colorDe(context, model)?.let { Estetica.colorPortada = it }
    }
    val ajustes = Estetica.ajustes
    val color by animateColorAsState(
        if (ajustes.fondoPortada) Estetica.colorPortada else COLORES[ajustes.color],
        tween(1400)
    )
    val base = MillenniumTheme.colors.background
    val claro = base.red + base.green + base.blue > 1.5f
    val fuerza = (0.25f + 0.22f * ajustes.intensidad) * (if (claro) 0.55f else 1f)
    val t = tiempoAnimado(sonando && !ajustes.ahorro)
    val tonos = listOf(vivo(color), vivo(Color(color.blue, color.red, color.green)), vivo(Color(color.green, color.blue, color.red)))
    return background(
        Brush.verticalGradient(
            listOf(lerp(base, color, fuerza), lerp(base, color, fuerza * 0.55f), lerp(base, color, 0.08f))
        )
    ).drawBehind {
        val s = t.value
        for (i in 0 until 3) {
            val centro = Offset(
                size.width * (0.5f + 0.45f * sin(s * (0.45f + i * 0.13f) + i * 2.1f)),
                size.height * (0.18f + i * 0.3f + 0.14f * cos(s * (0.35f + i * 0.1f) + i))
            )
            val radio = size.width * (0.85f + 0.18f * sin(s * 2.1f + i * 2f))
            drawCircle(
                Brush.radialGradient(
                    listOf(tonos[i].copy(alpha = (fuerza * 0.75f).coerceAtMost(0.65f)), Color.Transparent),
                    center = centro, radius = radio
                ),
                radius = radio, center = centro
            )
        }
    }
}

private fun vivo(c: Color): Color {
    val m = (c.red + c.green + c.blue) / 3f
    val r = (m + (c.red - m) * 1.8f).coerceIn(0f, 1f)
    val g = (m + (c.green - m) * 1.8f).coerceIn(0f, 1f)
    val b = (m + (c.blue - m) * 1.8f).coerceIn(0f, 1f)
    val k = 0.8f / maxOf(r, g, b, 0.2f)
    return Color((r * k).coerceAtMost(1f), (g * k).coerceAtMost(1f), (b * k).coerceAtMost(1f))
}

private fun azar(i: Int, semilla: Float): Float {
    val v = sin(i * 12.9898f + semilla) * 43758.547f
    return v - kotlin.math.floor(v)
}

private fun DrawScope.dibujarReloj(p: Float, fase: Float, cayendo: Boolean, tono: Color, arena: Color, borde: Color, tipo: Int) {
    val w = size.width
    val h = size.height
    val cx = w / 2
    val arriba = h * 0.09f
    val cuello = h * 0.5f
    val abajo = h * 0.91f
    val radio = w * 0.34f
    val r = w * 0.022f
    val alto = cuello - arriba

    val vidrio = Path().apply {
        moveTo(cx - radio, arriba)
        cubicTo(cx - radio, arriba + h * 0.22f, cx - r, cuello - h * 0.09f, cx - r, cuello)
        cubicTo(cx - r, cuello + h * 0.09f, cx - radio, abajo - h * 0.22f, cx - radio, abajo)
        lineTo(cx + radio, abajo)
        cubicTo(cx + radio, abajo - h * 0.22f, cx + r, cuello + h * 0.09f, cx + r, cuello)
        cubicTo(cx + r, cuello - h * 0.09f, cx + radio, arriba + h * 0.22f, cx + radio, arriba)
        close()
    }
    drawPath(vidrio, Brush.horizontalGradient(
        listOf(Color.White.copy(alpha = 0.16f), Color.White.copy(alpha = 0.03f), Color.White.copy(alpha = 0.11f)),
        startX = cx - radio, endX = cx + radio
    ))

    val queda = 1f - p
    val nivel = cuello - alto * 0.82f * queda.pow(0.6f)
    val hoyo = h * 0.075f * (p * 7f).coerceAtMost(1f) * queda
    val base = alto * 0.68f * p.pow(1.15f)
    val pico = h * 0.11f * (p * 6f).coerceAtMost(1f) * (1f - p * 0.55f)
    val cima = abajo - base - pico
    val sombraArena = lerp(arena, Color(0xFF3A2400), 0.28f)
    val relleno = Brush.horizontalGradient(listOf(sombraArena, arena, sombraArena), startX = cx - radio, endX = cx + radio)

    clipPath(vidrio) {
        if (queda > 0.002f) {
            val superior = Path().apply {
                moveTo(0f, nivel)
                if (tipo == 1 || tipo == 3) {
                    // Superficie líquida con olas
                    val ola = h * (if (tipo == 3) 0.012f else 0.007f)
                    for (k in 1..24) {
                        lineTo(w * k / 24f, nivel + sin(k * 0.8f + fase * (if (tipo == 3) 5f else 2f)) * ola)
                    }
                } else {
                    quadraticTo(cx, nivel + hoyo * 2f, w, nivel)
                }
                lineTo(w, cuello)
                lineTo(0f, cuello)
                close()
            }
            drawPath(superior, relleno)
            clipPath(superior) {
                for (i in 0 until 220) {
                    drawCircle(
                        if (i % 3 == 0) Color.White.copy(alpha = 0.35f) else sombraArena,
                        radius = w * 0.004f,
                        center = Offset(cx - radio + azar(i, 1f) * radio * 2, arriba + azar(i, 2f) * alto)
                    )
                }
            }
        }
        if (p > 0.001f) {
            val inferior = Path().apply {
                moveTo(cx - radio, abajo - base * 0.8f)
                cubicTo(cx - radio * 0.55f, abajo - base, cx - radio * 0.18f, cima, cx, cima)
                cubicTo(cx + radio * 0.18f, cima, cx + radio * 0.55f, abajo - base, cx + radio, abajo - base * 0.8f)
                lineTo(cx + radio, abajo)
                lineTo(cx - radio, abajo)
                close()
            }
            drawPath(inferior, relleno)
            clipPath(inferior) {
                for (i in 0 until 220) {
                    drawCircle(
                        if (i % 3 == 0) Color.White.copy(alpha = 0.35f) else sombraArena,
                        radius = w * 0.004f,
                        center = Offset(cx - radio + azar(i, 3f) * radio * 2, cuello + azar(i, 4f) * alto)
                    )
                }
            }
        }
        // Detalles propios de cada reloj
        if (tipo == 1 && p > 0.03f) {
            for (i in 0 until 9) {
                val t = (fase * 0.35f + azar(i, 11f)) % 1f
                val x = cx + (azar(i, 12f) - 0.5f) * radio * 1.4f
                val y = abajo - base * t
                val tam = w * (0.012f + 0.022f * azar(i, 13f))
                drawCircle(Color(0x55FFE08A), radius = tam * 1.7f, center = Offset(x, y))
                drawCircle(Color(0xFFFFC14D), radius = tam * (1f - t * 0.4f), center = Offset(x, y))
            }
        }
        if (tipo == 2) {
            for (i in 0 until 45) {
                val x = cx + (azar(i, 14f) - 0.5f) * radio * 1.7f
                val y = arriba + azar(i, 15f) * (abajo - arriba)
                val brilloEstrella = 0.5f + 0.5f * sin(fase * 3f + i)
                drawCircle(Color.White.copy(alpha = brilloEstrella * 0.8f), radius = w * 0.006f, center = Offset(x, y))
            }
        }
        if (cayendo && queda > 0.002f && tipo == 1) {
            drawLine(arena, Offset(cx, cuello - 4f), Offset(cx, cima), strokeWidth = w * 0.018f, cap = StrokeCap.Round)
            for (i in 0 until 5) {
                val t = (fase * 0.7f + i / 5f) % 1f
                val centro = Offset(cx, cuello + (cima - cuello) * t * t)
                drawCircle(arena.copy(alpha = 0.3f), radius = w * 0.05f, center = centro)
                drawCircle(arena, radius = w * 0.028f, center = centro)
            }
        } else if (cayendo && queda > 0.002f && tipo == 4) {
            for (i in 0 until 22) {
                val t = (fase * 1.6f + azar(i, 5f)) % 1f
                val x = cx + (azar(i, 6f) - 0.5f) * r * (1f + 2f * t)
                val y = cuello + (cima - cuello) * t * t
                val d = w * 0.016f
                rotate(fase * 200f + i * 40f, Offset(x, y)) {
                    drawRect(Color.White.copy(alpha = 0.85f), Offset(x - d / 2, y - d / 2), Size(d, d))
                }
            }
        } else if (cayendo && queda > 0.002f) {
            val caida = cima - cuello
            drawLine(arena.copy(alpha = 0.75f), Offset(cx, cuello - 4f), Offset(cx, cima), strokeWidth = w * 0.008f)
            // Granos con gravedad: se separan y aceleran al bajar
            for (i in 0 until 60) {
                val t = (fase * 2.2f + azar(i, 5f)) % 1f
                val x = cx + (azar(i, 6f) - 0.5f) * r * (0.7f + 1.6f * t)
                drawCircle(arena, radius = w * (0.004f + 0.004f * azar(i, 7f)), center = Offset(x, cuello + caida * t * t))
            }
            // Granos que rebotan en el montón
            for (i in 0 until 18) {
                val t = (fase * 3f + azar(i, 8f)) % 1f
                val lado = (azar(i, 9f) - 0.5f) * 2f
                val x = cx + lado * radio * 0.34f * t
                val y = cima - sin(t * PI.toFloat()) * h * 0.03f * azar(i, 10f) + pico * 0.55f * t * t
                drawCircle(arena.copy(alpha = 1f - t), radius = w * 0.005f, center = Offset(x, y))
            }
        }
    }

    drawPath(vidrio, borde.copy(alpha = 0.55f), style = Stroke(w * 0.012f))
    val brillo = Path().apply {
        moveTo(cx - radio * 0.82f, arriba + h * 0.03f)
        cubicTo(cx - radio * 0.82f, arriba + h * 0.18f, cx - radio * 0.3f, cuello - h * 0.12f, cx - radio * 0.14f, cuello - h * 0.06f)
    }
    drawPath(brillo, Color.White.copy(alpha = 0.45f), style = Stroke(w * 0.02f, cap = StrokeCap.Round))

    val madera = Brush.verticalGradient(
        listOf(lerp(tono, Color.White, 0.45f), tono, lerp(tono, Color.Black, 0.55f))
    )
    for (y in listOf(h * 0.02f, abajo)) {
        drawRoundRect(madera, Offset(cx - radio - w * 0.11f, y), Size((radio + w * 0.11f) * 2, h * 0.07f), CornerRadius(h * 0.025f))
    }
    for (x in listOf(cx - radio - w * 0.07f, cx + radio + w * 0.07f)) {
        drawLine(lerp(tono, Color.White, 0.25f), Offset(x, arriba), Offset(x, abajo), strokeWidth = w * 0.028f)
        drawCircle(lerp(tono, Color.White, 0.45f), radius = w * 0.028f, center = Offset(x, cuello))
    }
}

@Composable
internal fun RelojDeArena(sonando: Boolean, modifier: Modifier = Modifier) {
    var visto by remember { mutableIntStateOf(Estetica.vueltas) }
    val angulo = remember { Animatable(0f) }
    var fase by remember { mutableFloatStateOf(0f) }
    val vueltas = Estetica.vueltas
    val velocidad = Estetica.ajustes.velocidad
    LaunchedEffect(vueltas) {
        if (vueltas != visto) {
            angulo.animateTo(180f, tween(2400 - velocidad * 500, easing = FastOutSlowInEasing))
            angulo.snapTo(0f)
            visto = vueltas
        }
    }
    LaunchedEffect(sonando, velocidad) {
        while (sonando) {
            withFrameNanos { fase = ((it / 1_000_000L) % 100_000L) / 1000f * (0.5f + velocidad * 0.25f) }
        }
    }
    val tono = lerp(Estetica.colorPortada, Color(0xFF6B4A2B), 0.25f)
    val tipo = Estetica.ajustes.tipoReloj
    val arena = when (tipo) {
        1 -> Color(0xFFFF5A1F)
        2 -> Color(0xFF7B5CFF)
        3 -> Color(0xFF35B7F0)
        4 -> Color(0xFFBDEBFF)
        else -> if (Estetica.ajustes.arenaPortada) lerp(Estetica.colorPortada, ORO, 0.45f) else ORO
    }
    val borde = MillenniumTheme.colors.text
    Canvas(modifier.size(44.dp, 64.dp)) {
        val girando = vueltas != visto
        val p = if (girando) 1f else (Estetica.transcurrido.toFloat() / Estetica.totalMs).coerceIn(0f, 1f)
        rotate(angulo.value) {
            dibujarReloj(p, fase, sonando && !girando, tono, arena, borde, tipo)
        }
    }
}

@Composable
internal fun Chip(texto: String, activo: Boolean = false, onClick: () -> Unit) {
    val fg = MillenniumTheme.colors.text
    Box(
        Modifier
            .clip(RoundedCornerShape(50))
            .background(fg.copy(alpha = if (activo) 0.24f else 0.08f))
            .clickable(onClick = onClick)
            .padding(horizontal = 14.dp, vertical = 10.dp)
    ) { Text(texto) }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Fila(titulo: String, contenido: @Composable () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text(titulo)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            contenido()
        }
    }
}

@Composable
private fun Opciones(titulo: String, nombres: List<String>, actual: Int, elegir: (Int) -> Unit) {
    Fila(titulo) { nombres.forEachIndexed { i, t -> Chip(t, actual == i) { elegir(i) } } }
}

@Composable
private fun SiNo(titulo: String, valor: Boolean, cambiar: (Boolean) -> Unit) {
    Chip(if (valor) "$titulo: sí" else "$titulo: no", valor) { cambiar(!valor) }
}

@Composable
internal fun PanelEstetico(
    sonando: Boolean,
    player: AudioPlayerInterface = koinInject(),
    database: Database = koinInject(),
    nowPlaying: NowPlayingDisplay = koinInject()
) {
    LaunchedEffect(Unit) { Estetica.iniciar(database, player, nowPlaying) }
    val a = Estetica.ajustes
    var abierto by remember { mutableStateOf(false) }
    Column(
        Modifier.fillMaxWidth().padding(vertical = 16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        if (a.reloj) {
            val quedan = ((Estetica.totalMs - Estetica.transcurrido) / 60_000L).coerceAtLeast(0L)
            Text("Quedan ${quedan / 60} h ${quedan % 60} min")
        }
        Chip(if (abierto) "Cerrar" else "Personalizar", abierto) { abierto = !abierto }
        if (abierto) {
            Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(14.dp)) {
                Fila("Fondo") {
                    Chip("Según portada", a.fondoPortada) { Estetica.cambiar(a.copy(fondoPortada = true)) }
                    Chip("Mi color", !a.fondoPortada) { Estetica.cambiar(a.copy(fondoPortada = false)) }
                }
                if (!a.fondoPortada) {
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        COLORES.forEachIndexed { i, c ->
                            Box(
                                Modifier.size(if (a.color == i) 42.dp else 32.dp).clip(CircleShape)
                                    .background(c).clickable { Estetica.cambiar(a.copy(color = i)) }
                            )
                        }
                    }
                }
                Fila("Intensidad del color") {
                    listOf("Suave", "Media", "Fuerte").forEachIndexed { i, t ->
                        Chip(t, a.intensidad == i + 1) { Estetica.cambiar(a.copy(intensidad = i + 1)) }
                    }
                }
                Fila("Perfiles") {
                    PERFILES.forEachIndexed { i, perfil -> Chip(perfil.first) { Estetica.usarPerfil(i) } }
                }
                Fila("Guardar lo actual en") {
                    PERFILES.forEachIndexed { i, perfil -> Chip(perfil.first) { Estetica.guardarPerfil(i) } }
                }
                Opciones("Estilo del reproductor", listOf("Normal", "Vinilo", "Casete", "CD", "Neón"), a.estilo) {
                    Estetica.cambiar(a.copy(estilo = it))
                }
                Opciones("Partículas", listOf("Ninguna", "Lluvia", "Nieve", "Estrellas", "Luciérnagas"), a.particulas) {
                    Estetica.cambiar(a.copy(particulas = it))
                }
                Fila("Efectos") {
                    SiNo("Ondas", a.ondas) { Estetica.cambiar(a.copy(ondas = it)) }
                    SiNo("Brazo", a.brazo) { Estetica.cambiar(a.copy(brazo = it)) }
                    SiNo("Fondo difuso", a.difuso) { Estetica.cambiar(a.copy(difuso = it)) }
                    SiNo("Karaoke", a.karaoke) { Estetica.cambiar(a.copy(karaoke = it)) }
                    SiNo("Transiciones", a.transiciones) { Estetica.cambiar(a.copy(transiciones = it)) }
                }
                Fila("Funciones") {
                    SiNo("Gestos", a.gestos) { Estetica.cambiar(a.copy(gestos = it)) }
                    SiNo("Dormir al vaciarse", a.dormir) { Estetica.cambiar(a.copy(dormir = it)) }
                    SiNo("Ahorro de batería", a.ahorro) { Estetica.cambiar(a.copy(ahorro = it)) }
                    Chip("Modo coche") { Estetica.modoCoche = true }
                    Chip("Tarjeta para compartir") { Estetica.tarjeta = true }
                }
                Opciones("Tipo de reloj", listOf("Arena", "Lava", "Galaxia", "Agua", "Cristal"), a.tipoReloj) {
                    Estetica.cambiar(a.copy(tipoReloj = it))
                }
                EditorBotones()
                Estadisticas()
                Fila("Reloj") {
                    Chip("Mostrar", a.reloj) { Estetica.cambiar(a.copy(reloj = true)) }
                    Chip("Ocultar", !a.reloj) { Estetica.cambiar(a.copy(reloj = false)) }
                }
                Fila("Duración: ${a.horas} h") {
                    Chip("−") { Estetica.cambiar(a.copy(horas = (a.horas - 1).coerceAtLeast(1))) }
                    Chip("+") { Estetica.cambiar(a.copy(horas = (a.horas + 1).coerceAtMost(12))) }
                }
                Fila("Color de la arena") {
                    Chip("Portada", a.arenaPortada) { Estetica.cambiar(a.copy(arenaPortada = true)) }
                    Chip("Dorada", !a.arenaPortada) { Estetica.cambiar(a.copy(arenaPortada = false)) }
                }
                Fila("Velocidad de animación") {
                    listOf("Lenta", "Media", "Rápida").forEachIndexed { i, t ->
                        Chip(t, a.velocidad == i + 1) { Estetica.cambiar(a.copy(velocidad = i + 1)) }
                    }
                }
                Fila("Pruebas") {
                    Chip("Probar volteo") { Estetica.casiVaciar() }
                    Chip("Reiniciar") { Estetica.reiniciar() }
                }
            }
        }
    }
}
'''

EXTRAS = r'''
package org.spotube.spotube.modules.shell

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil3.compose.AsyncImage
import com.composeunstyled.LocalTextStyle
import com.composeunstyled.Text
import org.koin.compose.koinInject
import org.koin.compose.viewmodel.koinViewModel
import org.spotube.millennium.composables.MillenniumIconButton
import org.spotube.millennium.composables.MillenniumIconButtonStyle
import org.spotube.millennium.theme.MillenniumTheme
import org.spotube.spotube.core.audioplayer.LoopState
import org.spotube.spotube.core.audioplayer.QueueEntry
import org.spotube.spotube.core.audioplayer.crossfade.NowPlayingDisplay
import org.spotube.spotube.core.ui.theming.AppIcon
import org.spotube.spotube.modules.lyrics.LyricsViewLine
import org.spotube.spotube.modules.lyrics.LyricsViewModel
import org.spotube.spotube.modules.saved_tracks.SavedTracksRepository
import org.spotube.spotube.resources.iconsax.Iconsax
import org.spotube.spotube.resources.iconsax.IconsaxNext
import org.spotube.spotube.resources.iconsax.IconsaxPause
import org.spotube.spotube.resources.iconsax.IconsaxPlay
import org.spotube.spotube.resources.iconsax.IconsaxPrevious
import org.spotube.spotube.resources.iconsax.IconsaxRepeatMusic
import org.spotube.spotube.resources.iconsax.IconsaxRepeateMusic
import org.spotube.spotube.resources.iconsax.IconsaxRepeateOne
import org.spotube.spotube.resources.iconsax.IconsaxShuffle
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

/** Reloj de animación en segundos; se detiene cuando no hace falta. */
@Composable
internal fun tiempoAnimado(activo: Boolean): State<Float> {
    val t = remember { mutableFloatStateOf(0f) }
    LaunchedEffect(activo) {
        var anterior = 0L
        while (activo) {
            withFrameNanos {
                if (anterior != 0L) t.floatValue += (it - anterior) / 1_000_000_000f
                anterior = it
            }
        }
    }
    return t
}

private fun semilla(i: Int, s: Float): Float {
    val v = sin(i * 12.9898f + s) * 43758.547f
    return v - kotlin.math.floor(v)
}

@Composable
internal fun BoxScope.CapaAmbiente(model: Any?, sonando: Boolean) {
    val a = Estetica.ajustes
    if (a.ahorro) return
    val t by tiempoAnimado(sonando && (a.particulas != 0 || a.difuso))
    if (a.difuso && model != null) {
        AsyncImage(
            model = model,
            contentDescription = null,
            contentScale = ContentScale.Crop,
            modifier = Modifier.matchParentSize()
                .graphicsLayer {
                    scaleX = 1.3f + 0.08f * sin(t * 0.15f)
                    scaleY = scaleX
                    translationX = 30f * sin(t * 0.11f)
                }
                .blur(50.dp)
                .alpha(0.3f)
        )
    }
    if (a.particulas == 0) return
    val tinta = MillenniumTheme.colors.text
    Canvas(Modifier.matchParentSize()) {
        for (i in 0 until 70) {
            val x = semilla(i, 1f) * size.width
            val v = 0.5f + semilla(i, 2f)
            val y0 = semilla(i, 3f)
            when (a.particulas) {
                1 -> {
                    val y = ((y0 + t * v * 0.55f) % 1f) * size.height
                    drawLine(Color(0xFF8FC7FF).copy(alpha = 0.45f), Offset(x, y), Offset(x - 4f, y + 38f * v), strokeWidth = 3f)
                }
                2 -> {
                    val y = ((y0 + t * v * 0.05f) % 1f) * size.height
                    drawCircle(tinta.copy(alpha = 0.5f), radius = 3f + 5f * semilla(i, 4f), center = Offset(x + 25f * sin(t * v + i), y))
                }
                3 -> {
                    val brillo = abs(sin(t * v + i))
                    drawCircle(tinta.copy(alpha = 0.7f * brillo), radius = 2f + 3f * semilla(i, 4f), center = Offset(x, y0 * size.height))
                }
                else -> if (i < 30) {
                    val centro = Offset(x + 60f * sin(t * 0.4f * v + i), y0 * size.height + 45f * cos(t * 0.3f * v + i))
                    val luz = 0.4f + 0.6f * abs(sin(t * v + i))
                    drawCircle(Color(0xFFDFFF6B).copy(alpha = 0.22f * luz), radius = 16f, center = centro)
                    drawCircle(Color(0xFFF4FFB0).copy(alpha = luz), radius = 4f, center = centro)
                }
            }
        }
    }
}

/** Portada con estilos, ondas, transiciones y gestos. */
@Composable
internal fun PortadaEstilo(
    model: Any?,
    titulo: String,
    sonando: Boolean,
    onSiguiente: () -> Unit,
    onAnterior: () -> Unit,
    favoritos: SavedTracksRepository = koinInject(),
    nowPlaying: NowPlayingDisplay = koinInject()
) {
    val a = Estetica.ajustes
    val t by tiempoAnimado(sonando && !a.ahorro)
    val siguiente by rememberUpdatedState(onSiguiente)
    val anterior by rememberUpdatedState(onAnterior)
    var corazon by remember { mutableStateOf(false) }
    LaunchedEffect(corazon) {
        if (corazon) {
            kotlinx.coroutines.delay(900)
            corazon = false
        }
    }
    val gestos = if (!a.gestos) Modifier else Modifier
        .pointerInput(Unit) {
            var recorrido = 0f
            detectHorizontalDragGestures(
                onDragStart = { recorrido = 0f },
                onDragEnd = {
                    if (recorrido < -120f) siguiente() else if (recorrido > 120f) anterior()
                }
            ) { cambio, delta ->
                cambio.consume()
                recorrido += delta
            }
        }
        .pointerInput(Unit) {
            detectTapGestures(onDoubleTap = {
                val id = (nowPlaying.entry.value as? QueueEntry.StreamingTrack)?.track?.id
                if (id != null) {
                    if (id !in favoritos.savedTracksIdsFlow.value) favoritos.toggleSavedTrack(id, false)
                    corazon = true
                }
            })
        }

    Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
    Box(Modifier.weight(1f).fillMaxWidth().then(gestos), contentAlignment = Alignment.Center) {
        Box(Modifier.aspectRatio(1f, matchHeightConstraintsFirst = true), contentAlignment = Alignment.Center) {
        AnimatedContent(
            targetState = model,
            transitionSpec = {
                val ms = if (a.transiciones && !a.ahorro) 700 else 0
                (fadeIn(tween(ms)) + scaleIn(tween(ms), initialScale = 0.8f)) togetherWith
                    (fadeOut(tween(ms)) + scaleOut(tween(ms), targetScale = 1.15f))
            }
        ) { portada ->
            Disco(portada, titulo, a, t, sonando)
        }
        }
        if (a.reloj) RelojDeArena(sonando && !a.ahorro, Modifier.align(Alignment.TopStart))
        if (a.ondas && !a.ahorro) {
            val color = lerp(Estetica.colorPortada, Color.White, 0.55f)
            Canvas(Modifier.fillMaxSize()) {
                val n = 44
                val ancho = size.width / n
                for (i in 0 until n) {
                    // Movimiento decorativo, no analiza el audio
                    val nivel = if (sonando) abs(sin(t * 4f + i * 0.55f) * sin(t * 2.3f + i * 0.21f)) else 0.05f
                    val alto = size.height * (0.012f + 0.09f * nivel)
                    drawRoundRect(color.copy(alpha = 0.75f), Offset(i * ancho + ancho * 0.2f, size.height - alto), Size(ancho * 0.6f, alto), CornerRadius(ancho * 0.3f))
                }
            }
        }
        if (corazon) Text("♥", style = TextStyle(color = Color(0xFFFF4F6D), fontSize = 110.sp))
    }
    if (a.karaoke) {
        Box(Modifier.fillMaxWidth().height(84.dp), contentAlignment = Alignment.Center) {
            KaraokeTarjeta(onAbrir = {})
        }
    }
    }
}

@Composable
private fun Disco(portada: Any?, titulo: String, a: Ajustes, t: Float, sonando: Boolean) {
    val brazo by animateFloatAsState(if (sonando) 24f else 0f, tween(900))
    @Composable
    fun Imagen(modifier: Modifier) {
        AsyncImage(model = portada, contentDescription = titulo, modifier = modifier, contentScale = ContentScale.Crop)
    }
    val tono = Estetica.colorPortada
    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
        when (a.estilo) {
            1 -> {
                Canvas(Modifier.fillMaxSize(0.92f)) {
                    drawCircle(Color(0xFF101012))
                    for (i in 0 until 14) {
                        drawCircle(Color.White.copy(alpha = 0.07f), radius = size.minDimension * (0.29f + i * 0.0145f), style = Stroke(1.5f))
                    }
                }
                Imagen(Modifier.fillMaxSize(0.52f).graphicsLayer { rotationZ = t * 40f }.clip(CircleShape))
                Canvas(Modifier.fillMaxSize()) {
                    drawCircle(Color(0xFFE8E8E8), radius = size.minDimension * 0.014f)
                    if (a.brazo) {
                        val eje = Offset(size.width * 0.9f, size.height * 0.1f)
                        rotate(brazo, eje) {
                            val codo = Offset(size.width * 0.88f, size.height * 0.46f)
                            val punta = Offset(size.width * 0.8f, size.height * 0.56f)
                            drawLine(Color(0xFFD5D7DD), eje, codo, strokeWidth = size.width * 0.018f, cap = StrokeCap.Round)
                            drawLine(Color(0xFFD5D7DD), codo, punta, strokeWidth = size.width * 0.018f, cap = StrokeCap.Round)
                            drawCircle(Color(0xFF3A3A40), radius = size.width * 0.028f, center = punta)
                        }
                        drawCircle(Color(0xFF9EA0A8), radius = size.width * 0.05f, center = eje)
                    }
                }
            }
            2 -> {
                Canvas(Modifier.fillMaxWidth().aspectRatio(1.55f)) {
                    drawRoundRect(lerp(tono, Color.Black, 0.45f), cornerRadius = CornerRadius(size.width * 0.05f))
                }
                Imagen(Modifier.fillMaxWidth(0.86f).aspectRatio(2.1f).clip(RoundedCornerShape(10.dp)))
                Canvas(Modifier.fillMaxWidth().aspectRatio(1.55f)) {
                    for (x in listOf(size.width * 0.3f, size.width * 0.7f)) {
                        val centro = Offset(x, size.height * 0.52f)
                        val radio = size.width * 0.085f
                        drawCircle(Color(0xFF15151A), radius = radio, center = centro)
                        for (k in 0 until 6) {
                            val ang = t * 2.5f + k * (PI.toFloat() / 3f)
                            drawLine(Color.White, centro, Offset(x + cos(ang) * radio * 0.75f, centro.y + sin(ang) * radio * 0.75f), strokeWidth = size.width * 0.012f)
                        }
                    }
                }
            }
            3 -> {
                Imagen(Modifier.fillMaxSize(0.9f).graphicsLayer { rotationZ = t * 90f }.clip(CircleShape))
                Canvas(Modifier.fillMaxSize(0.9f)) {
                    rotate(t * 30f) {
                        drawCircle(Brush.sweepGradient(listOf(Color.Transparent, Color(0x55FF5EDB), Color(0x555EF2FF), Color.Transparent, Color(0x55FFF15E), Color.Transparent)))
                    }
                    drawCircle(Color(0xCCD8DAE0), radius = size.minDimension * 0.1f)
                    drawCircle(Color(0xFF141418), radius = size.minDimension * 0.045f)
                }
            }
            4 -> {
                Imagen(Modifier.fillMaxSize(0.82f).clip(RoundedCornerShape(24.dp)))
                Canvas(Modifier.fillMaxSize(0.84f)) {
                    val pulso = 0.6f + 0.4f * sin(t * 3f)
                    val neon = lerp(tono, Color(0xFF33F6FF), 0.6f)
                    for (k in 3 downTo 0) {
                        drawRoundRect(neon.copy(alpha = if (k == 0) 1f else 0.18f * pulso), cornerRadius = CornerRadius(24.dp.toPx()), style = Stroke(4f + k * 12f))
                    }
                }
            }
            else -> Imagen(Modifier.fillMaxSize())
        }
    }
}

private val NOMBRES = mapOf('a' to "Aleatorio", 'm' to "Anterior", 'p' to "Play", 'r' to "Siguiente", 'b' to "Repetir")

@Composable
internal fun BotonesReproductor(
    modifier: Modifier,
    sonando: Boolean,
    aleatorio: Boolean,
    repetir: LoopState,
    invitado: Boolean,
    activo: Color,
    inactivo: Color,
    tamanoPlay: Dp,
    onAleatorio: () -> Unit,
    onAnterior: () -> Unit,
    onPlay: () -> Unit,
    onSiguiente: () -> Unit,
    onRepetir: () -> Unit
) {
    val a = Estetica.ajustes
    val escala = 1f + (a.tamano - 1) * 0.15f
    Row(modifier.padding(vertical = ((a.tamano - 1) * 8).dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
        for (id in a.orden) {
            if (id in a.ocultos && id != 'p') continue
            Box(Modifier.graphicsLayer { scaleX = escala; scaleY = escala }) {
                MillenniumIconButton(
                    onClick = when (id) { 'a' -> onAleatorio; 'm' -> onAnterior; 'p' -> onPlay; 'r' -> onSiguiente; else -> onRepetir },
                    enabled = id == 'p' || !invitado,
                    style = if (id == 'p') MillenniumIconButtonStyle.Primary else MillenniumIconButtonStyle.Quiet
                ) {
                    when (id) {
                        'a' -> AppIcon(Iconsax.IconsaxShuffle, contentDescription = NOMBRES[id], tint = if (aleatorio) activo else inactivo)
                        'm' -> AppIcon(Iconsax.IconsaxPrevious, contentDescription = NOMBRES[id])
                        'p' -> AppIcon(
                            if (sonando) Iconsax.IconsaxPause else Iconsax.IconsaxPlay,
                            contentDescription = if (sonando) "Pausar" else "Reproducir",
                            modifier = Modifier.size(tamanoPlay),
                            tint = LocalTextStyle.current.color
                        )
                        'r' -> AppIcon(Iconsax.IconsaxNext, contentDescription = NOMBRES[id])
                        else -> AppIcon(
                            when (repetir) {
                                LoopState.NONE -> Iconsax.IconsaxRepeateMusic
                                LoopState.ONE -> Iconsax.IconsaxRepeateOne
                                LoopState.ALL -> Iconsax.IconsaxRepeatMusic
                            },
                            contentDescription = NOMBRES[id],
                            tint = if (repetir == LoopState.NONE) inactivo else activo
                        )
                    }
                }
            }
        }
    }
}

@Composable
internal fun EditorBotones() {
    val a = Estetica.ajustes
    fun mover(i: Int, paso: Int) {
        val j = i + paso
        if (j !in a.orden.indices) return
        val lista = a.orden.toMutableList()
        lista[i] = lista[j].also { lista[j] = lista[i] }
        Estetica.cambiar(a.copy(orden = lista.joinToString("")))
    }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Botones: mover, ocultar y agrandar")
        a.orden.forEachIndexed { i, id ->
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                Text(NOMBRES[id].orEmpty(), modifier = Modifier.weight(1f))
                Chip("◀") { mover(i, -1) }
                Chip("▶") { mover(i, 1) }
                if (id != 'p') {
                    val oculto = id in a.ocultos
                    Chip(if (oculto) "Mostrar" else "Ocultar", oculto) {
                        Estetica.cambiar(a.copy(ocultos = if (oculto) a.ocultos.replace(id.toString(), "") else a.ocultos + id))
                    }
                }
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf("Chico", "Mediano", "Grande").forEachIndexed { i, nombre ->
                Chip(nombre, a.tamano == i + 1) { Estetica.cambiar(a.copy(tamano = i + 1)) }
            }
        }
    }
}

@Composable
internal fun Estadisticas() {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        val min = Estetica.escuchado / 60_000L
        Text("Tus estadísticas: ${min / 60} h ${min % 60} min escuchados")
        Estetica.artistas.entries.sortedByDescending { it.value }.take(5).forEachIndexed { i, e ->
            Text("${i + 1}. ${e.key} · ${e.value / 60_000L} min")
        }
    }
}

@Composable
internal fun KaraokeTarjeta(onAbrir: () -> Unit, viewModel: LyricsViewModel = koinViewModel()) {
    if (!Estetica.ajustes.karaoke) return
    val estado by viewModel.uiState.collectAsState()
    val reloj by viewModel.clock.collectAsState()
    if (!estado.isSynced || estado.isLoading) return
    val linea = estado.lines.getOrNull(estado.focusIndex) as? LyricsViewLine.Vocal 
    var ahora by remember { mutableLongStateOf(0L) }
    LaunchedEffect(reloj) {
        ahora = reloj.nowMs()
        while (reloj.playing) {
            withFrameNanos { ahora = reloj.nowMs() }
        }
    }
    if (linea == null) {
        Text("♪", style = TextStyle(color = MillenniumTheme.colors.text, fontSize = 24.sp))
        return
    }
    val proxima = estado.lines.getOrNull(estado.focusIndex + 1) as? LyricsViewLine.Vocal
    val avance = ((ahora - linea.start).toFloat() / (linea.end - linea.start).coerceAtLeast(1L)).coerceIn(0f, 1f)
    val base = MillenniumTheme.colors.text
    val brillo = lerp(Estetica.colorPortada, base, 0.35f)
    Column(Modifier.fillMaxWidth().clickable(onClick = onAbrir), horizontalAlignment = Alignment.CenterHorizontally) {
    Text(
        linea.text,
        modifier = Modifier.fillMaxWidth(),
        style = TextStyle(
            brush = Brush.horizontalGradient(0f to brillo, avance to brillo, (avance + 0.001f).coerceAtMost(1f) to base.copy(alpha = 0.35f), 1f to base.copy(alpha = 0.35f)),
            fontSize = 20.sp,
            textAlign = TextAlign.Center
        )
    )
    if (proxima != null) Text(proxima.text, style = TextStyle(color = base.copy(alpha = 0.45f), fontSize = 14.sp, textAlign = TextAlign.Center))
    }
}

/** Modo coche y tarjeta para compartir, a pantalla completa. */
@Composable
internal fun Superposiciones(
    model: Any?,
    titulo: String,
    artistas: String,
    sonando: Boolean,
    onAnterior: () -> Unit,
    onPlay: () -> Unit,
    onSiguiente: () -> Unit
) {
    if (!Estetica.modoCoche && !Estetica.tarjeta) return
    val fondo = lerp(Color.Black, Estetica.colorPortada, if (Estetica.tarjeta) 0.6f else 0.15f)
    Column(
        Modifier.fillMaxSize().background(fondo).pointerInput(Unit) { detectTapGestures { } }.padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.SpaceEvenly
    ) {
        val grande = TextStyle(color = Color.White, fontSize = 30.sp, textAlign = TextAlign.Center)
        val chico = TextStyle(color = Color.White.copy(alpha = 0.75f), fontSize = 18.sp, textAlign = TextAlign.Center)
        if (Estetica.tarjeta) {
            Text("Estoy escuchando ♫", style = chico)
            AsyncImage(model = model, contentDescription = titulo, contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxWidth(0.85f).aspectRatio(1f).clip(RoundedCornerShape(28.dp)))
            Text(titulo, style = grande)
            Text(artistas, style = chico)
            Text("Toca aquí para cerrar", style = chico, modifier = Modifier.clickable { Estetica.tarjeta = false })
        } else {
            Text(titulo, style = grande, maxLines = 2)
            Text(artistas, style = chico, maxLines = 1)
            @Composable
            fun Gigante(texto: String, accion: () -> Unit) {
                Box(
                    Modifier.fillMaxWidth().aspectRatio(2.6f).clip(RoundedCornerShape(30.dp))
                        .background(Color.White.copy(alpha = 0.14f)).clickable(onClick = accion),
                    contentAlignment = Alignment.Center
                ) { Text(texto, style = grande) }
            }
            Gigante(if (sonando) "Pausar" else "Reproducir", onPlay)
            Gigante("Siguiente", onSiguiente)
            Gigante("Anterior", onAnterior)
            Text("Salir del modo coche", style = chico, modifier = Modifier.clickable { Estetica.modoCoche = false }.padding(12.dp))
        }
    }
}
'''

def actual(cuerpo, extra=""):
    return ("package org.spotube.spotube.modules.shell\n\n" + extra +
            "import coil3.request.ImageRequest\n\n"
            "internal actual fun ImageRequest.Builder.sinBitmapDeHardware(): ImageRequest.Builder = " + cuerpo + "\n")

def escribir(ruta, texto):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")

def cambiar(ruta, viejo, nuevo):
    texto = ruta.read_text(encoding="utf-8")
    if texto.count(viejo) != 1:
        sys.exit(f"ERROR: no encontré donde aplicar el cambio en {ruta.name}: {viejo!r}")
    ruta.write_text(texto.replace(viejo, nuevo), encoding="utf-8")

escribir(SRC / "commonMain" / PKG / "EsteticaReloj.kt", ESTETICA.lstrip())
escribir(SRC / "commonMain" / PKG / "EsteticaExtras.kt", EXTRAS.lstrip())
escribir(SRC / "androidMain" / PKG / "EsteticaReloj.android.kt",
         actual("allowHardware(false)", "import coil3.request.allowHardware\n"))
escribir(SRC / "jvmMain" / PKG / "EsteticaReloj.jvm.kt", actual("this"))
escribir(SRC / "iosMain" / PKG / "EsteticaReloj.ios.kt", actual("this"))

player = SRC / "commonMain" / PKG / "AppExpandedPlayer.kt"
cambiar(player, "modifier.fillMaxSize().appBackground())",
        "modifier.fillMaxSize().appBackground().fondoPortada(playerUiState.coverModel, playerUiState.isPlaying))")
def entre(ruta, inicio, final, nuevo):
    """Sustituye desde `inicio` hasta justo antes de `final`."""
    texto = ruta.read_text(encoding="utf-8")
    a = texto.find(inicio)
    b = texto.find(final, a + 1)
    if a < 0 or b < 0 or texto.count(inicio) != 1:
        sys.exit(f"ERROR: no encontré el bloque en {ruta.name}: {inicio!r}")
    ruta.write_text(texto[:a] + nuevo + texto[b:], encoding="utf-8")

entre(player, "                    AsyncImage(\n                        model = coverModel,",
      "                }\n            }\n\n            Row(",
      """                    PortadaEstilo(
                        model = coverModel,
                        titulo = playerUiState.title,
                        sonando = playerUiState.isPlaying,
                        onSiguiente = ::onSkipNext,
                        onAnterior = ::onSkipPrevious
                    )
""")
entre(player, "                Row(\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .padding(transport.controlsPadding),",
      "\n            }\n\n            LyricsPreviewCard(",
      """                BotonesReproductor(
                    modifier = Modifier.fillMaxWidth().padding(transport.controlsPadding),
                    sonando = playerUiState.isPlaying || playerUiState.isBuffering,
                    aleatorio = playerUiState.isShuffling,
                    repetir = playerUiState.loopState,
                    invitado = isJamGuest,
                    activo = transport.activeTint,
                    inactivo = transport.inactiveTint,
                    tamanoPlay = transport.playIconSize,
                    onAleatorio = ::onShuffleToggle,
                    onAnterior = ::onSkipPrevious,
                    onPlay = ::onPlayPause,
                    onSiguiente = ::onSkipNext,
                    onRepetir = ::onLoopToggle
                )""")
cambiar(player, "            LyricsPreviewCard(\n",
        "            PanelEstetico(sonando = playerUiState.isPlaying)\n\n            LyricsPreviewCard(\n")
cambiar(player, "        MillenniumModalBottomSheet(\n            state = moreOptionsSheetState,",
        "        CapaAmbiente(playerUiState.coverModel, playerUiState.isPlaying)\n\n        MillenniumModalBottomSheet(\n            state = moreOptionsSheetState,")
cambiar(player, "        MillenniumSnackbarHost(\n",
        """        Superposiciones(
            model = playerUiState.coverModel,
            titulo = playerUiState.title,
            artistas = playerUiState.artists,
            sonando = playerUiState.isPlaying,
            onAnterior = ::onSkipPrevious,
            onPlay = ::onPlayPause,
            onSiguiente = ::onSkipNext
        )

        MillenniumSnackbarHost(
""")

# Se instala aparte, sin chocar con el Spotube oficial
cambiar(APP / "composeApp/build.gradle.kts", 'getByName("debug") {',
        'getByName("debug") {\n            applicationIdSuffix = ".nuestro"')
# Bienvenida: sin la pestaña Apoyo y con el botón por encima de la barra de navegación
bienvenida = SRC / "commonMain/kotlin/org/spotube/spotube/modules/welcome"
contenido = bienvenida / "WelcomeContent.kt"
pantalla = bienvenida / "WelcomeScreen.kt"
cambiar(contenido, "    Res.string.welcome_step_support,\n", "")
cambiar(contenido, "    Res.string.welcome_next,\n" * 3, "    Res.string.welcome_next,\n" * 2)
entre(pantalla, "            1 -> DonationPage(", "            else -> HowItWorksPage(",
      "            1 -> AppearancePage()\n\n            2 -> PluginsPage()\n\n")
cambiar(pantalla, "Column(modifier = Modifier.fillMaxSize()) {",
        "Column(modifier = Modifier.fillMaxSize().navigationBarsPadding()) {")
cambiar(pantalla, "import androidx.compose.foundation.layout.fillMaxSize\n",
        "import androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.navigationBarsPadding\n")

# Nombre "Samsongsss" e icono propio
import base64, re
res = APP / "composeApp/src/androidMain/res"
comunes = SRC / "commonMain/composeResources"
cambiar(res / "values/strings.xml", ">Spotube</string>", ">Samsongsss</string>")
for f in comunes.glob("values*/strings.xml"):
    t = f.read_text(encoding="utf-8")
    f.write_text(re.sub(r'(name="welcome_app_name">)[^<]*<', r"\1Samsongsss<", t), encoding="utf-8")
modulos = SRC / "commonMain/kotlin/org/spotube/spotube/modules"
cambiar(modulos / "shell/AppSidebar.kt", 'text = "Spotube",', 'text = "Samsongsss",')
cambiar(modulos / "home/HomeScreen.kt", '"Spotube",', '"Samsongsss",')
media = APP / "composeApp/src/androidMain/kotlin/org/spotube/spotube/media"
cambiar(media / "PlaybackService.kt", '.setContentTitle("Spotube")', '.setContentTitle("Samsongsss")')
cambiar(media / "MediaBrowseHelper.kt", '.setTitle("Spotube")', '.setTitle("Samsongsss")')
escribir(res / "drawable/samsongsss_fondo.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android" xmlns:aapt="http://schemas.android.com/aapt" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
<path android:pathData="M0,0h108v108h-108z"><aapt:attr name="android:fillColor"><gradient android:type="linear" android:startX="0" android:startY="0" android:endX="108" android:endY="108"><item android:offset="0.0" android:color="#FF3B1464"/><item android:offset="0.5" android:color="#FF160B33"/><item android:offset="1.0" android:color="#FF07131F"/></gradient></aapt:attr></path>
<path android:pathData="M0,0h108v108h-108z"><aapt:attr name="android:fillColor"><gradient android:type="radial" android:centerX="18" android:centerY="20" android:gradientRadius="66"><item android:offset="0.0" android:color="#B0FF3D81"/><item android:offset="1.0" android:color="#00FF3D81"/></gradient></aapt:attr></path>
<path android:pathData="M0,0h108v108h-108z"><aapt:attr name="android:fillColor"><gradient android:type="radial" android:centerX="94" android:centerY="92" android:gradientRadius="70"><item android:offset="0.0" android:color="#9019D3E6"/><item android:offset="1.0" android:color="#0019D3E6"/></gradient></aapt:attr></path>
</vector>
''')
escribir(res / "drawable/samsongsss_frente.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android" xmlns:aapt="http://schemas.android.com/aapt" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
<path android:pathData="M22,54a32,32 0 1,0 64,0a32,32 0 1,0 -64,0z" android:fillColor="#FF0D0B14"></path>
<path android:pathData="M25.5,54a28.5,28.5 0 1,0 57.0,0a28.5,28.5 0 1,0 -57.0,0zM28.5,54a25.5,25.5 0 1,0 51.0,0a25.5,25.5 0 1,0 -51.0,0zM31.5,54a22.5,22.5 0 1,0 45.0,0a22.5,22.5 0 1,0 -45.0,0z" android:strokeColor="#30FFFFFF" android:strokeWidth="0.6" android:strokeLineCap="round"></path>
<path android:pathData="M22,54a32,32 0 1,0 64,0a32,32 0 1,0 -64,0z" android:strokeWidth="2.4" android:strokeLineCap="round"><aapt:attr name="android:strokeColor"><gradient android:type="linear" android:startX="24" android:startY="24" android:endX="84" android:endY="84"><item android:offset="0.0" android:color="#FFFF3D81"/><item android:offset="0.5" android:color="#FFFFC857"/><item android:offset="1.0" android:color="#FF2FE6F5"/></gradient></aapt:attr></path>
<path android:pathData="M30.5,47A24.5,24.5 0 0,1 47,30.5" android:strokeColor="#A0FFFFFF" android:strokeWidth="1.6" android:strokeLineCap="round"></path>
<path android:pathData="M36,54a18,18 0 1,0 36,0a18,18 0 1,0 -36,0z"><aapt:attr name="android:fillColor"><gradient android:type="linear" android:startX="38" android:startY="38" android:endX="70" android:endY="70"><item android:offset="0.0" android:color="#FFFFD978"/><item android:offset="0.5" android:color="#FFFF8A3D"/><item android:offset="1.0" android:color="#FFE0336F"/></gradient></aapt:attr></path>
<path android:pathData="M46.5,45.5C46.5,50 52.6,51.5 52.6,54C52.6,56.5 46.5,58 46.5,62.5H61.5C61.5,58 55.4,56.5 55.4,54C55.4,51.5 61.5,50 61.5,45.5Z" android:fillColor="#FF24103D"></path>
<path android:pathData="M49.2,48.5H58.8C57.4,50.8 54.8,51.8 54,53.4C53.2,51.8 50.6,50.8 49.2,48.5ZM54,56.8L59.4,62.5H48.6Z" android:fillColor="#FFFFD978"></path>
<path android:pathData="M44.5,44H63.5M44.5,64H63.5" android:strokeColor="#FF24103D" android:strokeWidth="2.6" android:strokeLineCap="round"></path>
</vector>
''')
escribir(res / "drawable/samsongsss_mono.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android" xmlns:aapt="http://schemas.android.com/aapt" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
<path android:pathData="M22,54a32,32 0 1,0 64,0a32,32 0 1,0 -64,0z" android:strokeColor="#FFFFFFFF" android:strokeWidth="3" android:strokeLineCap="round"></path>
<path android:pathData="M29,54a25,25 0 1,0 50,0a25,25 0 1,0 -50,0z" android:strokeColor="#FFFFFFFF" android:strokeWidth="1" android:strokeLineCap="round"></path>
<path android:pathData="M36,54a18,18 0 1,0 36,0a18,18 0 1,0 -36,0z" android:strokeColor="#FFFFFFFF" android:strokeWidth="2" android:strokeLineCap="round"></path>
<path android:pathData="M46.5,45.5C46.5,50 52.6,51.5 52.6,54C52.6,56.5 46.5,58 46.5,62.5H61.5C61.5,58 55.4,56.5 55.4,54C55.4,51.5 61.5,50 61.5,45.5Z" android:fillColor="#FFFFFFFF"></path>
<path android:pathData="M44.5,44H63.5M44.5,64H63.5" android:strokeColor="#FFFFFFFF" android:strokeWidth="2.6" android:strokeLineCap="round"></path>
</vector>
''')
adaptable = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/samsongsss_fondo" />
    <foreground android:drawable="@drawable/samsongsss_frente" />
    <monochrome android:drawable="@drawable/samsongsss_mono" />
</adaptive-icon>
"""
for n in ("ic_launcher.xml", "ic_launcher_round.xml"):
    escribir(res / "mipmap-anydpi-v26" / n, adaptable)
(comunes / "drawable/spotube_logo.png").write_bytes(base64.b64decode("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"))

print("Cambios aplicados")
