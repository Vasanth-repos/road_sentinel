package com.roadsentinel.mobile.voice

import android.content.Context
import android.speech.tts.TextToSpeech
import java.util.Locale

class VoiceAdvisoryEngine(context: Context, private val enabled: () -> Boolean = { false }) : TextToSpeech.OnInitListener {
    private val speech = TextToSpeech(context.applicationContext, this)
    private var ready = false
    private var lastMessage: String? = null
    private var lastSpokenAt = 0L

    override fun onInit(status: Int) {
        ready = status == TextToSpeech.SUCCESS
        if (ready) speech.language = Locale.getDefault()
    }

    fun speakVerified(message: String, nowMillis: Long = System.currentTimeMillis()): Boolean {
        if (!enabled() || !ready || message.isBlank()) return false
        if (message == lastMessage && nowMillis - lastSpokenAt < 30_000L) return false
        lastMessage = message
        lastSpokenAt = nowMillis
        speech.speak(message, TextToSpeech.QUEUE_FLUSH, null, "road-sentinel-advisory")
        return true
    }

    fun close() { speech.shutdown() }
}
