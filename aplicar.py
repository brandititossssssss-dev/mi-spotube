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
print("Cambios aplicados")
