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
    val vinilo: Boolean = true,
    val reloj: Boolean = true,
    val horas: Int = 3,
    val arenaPortada: Boolean = true,
    val velocidad: Int = 2
) {
    fun guardar() = listOf(fondoPortada, color, intensidad, vinilo, reloj, horas, arenaPortada, velocidad)
        .joinToString(",")

    companion object {
        fun leer(texto: String?): Ajustes {
            val p = texto?.split(",") ?: return Ajustes()
            if (p.size != 8) return Ajustes()
            return Ajustes(
                p[0].toBoolean(), (p[1].toIntOrNull() ?: 0).coerceIn(0, COLORES.lastIndex),
                (p[2].toIntOrNull() ?: 2).coerceIn(1, 3), p[3].toBoolean(), p[4].toBoolean(),
                (p[5].toIntOrNull() ?: 3).coerceIn(1, 12), p[6].toBoolean(),
                (p[7].toIntOrNull() ?: 2).coerceIn(1, 3)
            )
        }
    }
}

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

    val totalMs: Long get() = ajustes.horas * 3_600_000L

    fun iniciar(database: Database, player: AudioPlayerInterface) {
        if (iniciado) return
        iniciado = true
        db = database
        scope.launch {
            val datos = database.settingsDataStore.data.first()
            ajustes = Ajustes.leer(datos[claveAjustes])
            transcurrido = datos[claveTiempo] ?: 0L
            var marca = TimeSource.Monotonic.markNow()
            var sinGuardar = 0
            while (true) {
                delay(1000)
                val paso = marca.elapsedNow().inWholeMilliseconds
                marca = TimeSource.Monotonic.markNow()
                if (player.playerStateFlow.value != PlayerState.PLAYING) continue
                if (transcurrido + paso >= totalMs) {
                    transcurrido = 0L
                    vueltas++
                } else {
                    transcurrido += paso
                }
                if (++sinGuardar >= 10) {
                    sinGuardar = 0
                    database.settingsDataStore.edit { it[claveTiempo] = transcurrido }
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
    val request = ImageRequest.Builder(context).data(model).size(64).sinBitmapDeHardware().build()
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
internal fun Modifier.fondoPortada(model: Any?): Modifier {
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
    val fuerza = (0.2f + 0.2f * ajustes.intensidad) * (if (claro) 0.6f else 1f)
    return background(
        Brush.verticalGradient(
            listOf(lerp(base, color, fuerza), lerp(base, color, fuerza * 0.55f), lerp(base, color, 0.08f))
        )
    )
}

@Composable
internal fun Modifier.vinilo(sonando: Boolean): Modifier {
    if (!Estetica.ajustes.vinilo) return this
    val giro = remember { Animatable(0f) }
    LaunchedEffect(sonando) {
        while (sonando) {
            giro.animateTo(giro.value + 360f, tween(14_000, easing = LinearEasing))
        }
    }
    return graphicsLayer {
        rotationZ = giro.value
        shape = CircleShape
        clip = true
    }
}

private fun azar(i: Int, semilla: Float): Float {
    val v = sin(i * 12.9898f + semilla) * 43758.547f
    return v - kotlin.math.floor(v)
}

private fun DrawScope.dibujarReloj(p: Float, fase: Float, cayendo: Boolean, tono: Color, arena: Color, borde: Color) {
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
                quadraticTo(cx, nivel + hoyo * 2f, w, nivel)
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
        if (cayendo && queda > 0.002f) {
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
private fun RelojDeArena(sonando: Boolean) {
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
    val arena = if (Estetica.ajustes.arenaPortada) lerp(Estetica.colorPortada, ORO, 0.45f) else ORO
    val borde = MillenniumTheme.colors.text
    Canvas(Modifier.size(170.dp, 250.dp)) {
        val girando = vueltas != visto
        val p = if (girando) 1f else (Estetica.transcurrido.toFloat() / Estetica.totalMs).coerceIn(0f, 1f)
        rotate(angulo.value) {
            dibujarReloj(p, fase, sonando && !girando, tono, arena, borde)
        }
    }
}

@Composable
private fun Chip(texto: String, activo: Boolean = false, onClick: () -> Unit) {
    val fg = MillenniumTheme.colors.text
    Box(
        Modifier
            .clip(RoundedCornerShape(50))
            .background(fg.copy(alpha = if (activo) 0.24f else 0.08f))
            .clickable(onClick = onClick)
            .padding(horizontal = 14.dp, vertical = 10.dp)
    ) { Text(texto) }
}

@Composable
private fun Fila(titulo: String, contenido: @Composable () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text(titulo)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
            contenido()
        }
    }
}

@Composable
internal fun PanelEstetico(
    sonando: Boolean,
    player: AudioPlayerInterface = koinInject(),
    database: Database = koinInject()
) {
    LaunchedEffect(Unit) { Estetica.iniciar(database, player) }
    val a = Estetica.ajustes
    var abierto by remember { mutableStateOf(false) }
    Column(
        Modifier.fillMaxWidth().padding(vertical = 16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        if (a.reloj) {
            RelojDeArena(sonando)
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
                Fila("Portada") {
                    Chip("Vinilo", a.vinilo) { Estetica.cambiar(a.copy(vinilo = true)) }
                    Chip("Normal", !a.vinilo) { Estetica.cambiar(a.copy(vinilo = false)) }
                }
                Fila("Reloj de arena") {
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
escribir(SRC / "androidMain" / PKG / "EsteticaReloj.android.kt",
         actual("allowHardware(false)", "import coil3.request.allowHardware\n"))
escribir(SRC / "jvmMain" / PKG / "EsteticaReloj.jvm.kt", actual("this"))
escribir(SRC / "iosMain" / PKG / "EsteticaReloj.ios.kt", actual("this"))

player = SRC / "commonMain" / PKG / "AppExpandedPlayer.kt"
cambiar(player, "modifier.fillMaxSize().appBackground())",
        "modifier.fillMaxSize().appBackground().fondoPortada(playerUiState.coverModel))")
cambiar(player, ".clip(art.shape)", ".vinilo(playerUiState.isPlaying)\n                        .clip(art.shape)")
cambiar(player, "            LyricsPreviewCard(\n",
        "            PanelEstetico(sonando = playerUiState.isPlaying)\n\n            LyricsPreviewCard(\n")

# Se instala aparte, sin chocar con el Spotube oficial
cambiar(APP / "composeApp/build.gradle.kts", 'getByName("debug") {',
        'getByName("debug") {\n            applicationIdSuffix = ".nuestro"')
print("Cambios aplicados")
