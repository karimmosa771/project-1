package org.riwaq.companion

import android.app.*
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import okhttp3.*
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class SyncService : Service() {
    private val client = OkHttpClient.Builder().pingInterval(25, TimeUnit.SECONDS).build()
    private var socket: WebSocket? = null
    private var reconnect = true
    private var retry = 0

    override fun onCreate() {
        super.onCreate()
        createChannel()
        startForeground(7401, notification("جاهز للربط مع الكمبيوتر"))
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        reconnect = true
        connectFromSavedPair()
        return START_STICKY
    }

    private fun connectFromSavedPair() {
        val prefs = getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val raw = prefs.getString(KEY_PAIR, null) ?: return
        try {
            val pair = JSONObject(raw)
            val base = pair.getString("relay_url").trimEnd('/')
            val id = pair.getString("device_id")
            val token = pair.getString("token")
            val sep = if (base.contains('?')) "&" else "?"
            val url = "$base/$id${sep}role=phone"
            socket?.close(1000, "reconnect")
            socket = client.newWebSocket(Request.Builder().url(url).header("Authorization", "Bearer $token").build(), object : WebSocketListener() {
                override fun onOpen(webSocket: WebSocket, response: Response) {
                    CompanionSocket.active = webSocket
                    retry = 0
                    updateNotification("متصل بالكمبيوتر")
                    prefs.edit().putBoolean(KEY_CONNECTED, true).apply()
                }
                override fun onMessage(webSocket: WebSocket, text: String) {
                    try {
                        val message = JSONObject(text)
                        if (message.optString("type") == "snapshot") {
                            val data = message.optJSONObject("data") ?: JSONObject()
                            val state = data.optJSONObject("state.json")
                            val locked = state != null && (state.has("Phase") || state.optString("Mode") == "emergency")
                            val target = java.io.File(filesDir, SNAPSHOT_FILE)
                            val temp = java.io.File(filesDir, "$SNAPSHOT_FILE.tmp")
                            temp.writeText(text, Charsets.UTF_8)
                            try { java.nio.file.Files.move(temp.toPath(), target.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING, java.nio.file.StandardCopyOption.ATOMIC_MOVE) }
                            catch (_: Exception) { temp.copyTo(target, overwrite = true); temp.delete() }
                            prefs.edit().putBoolean(KEY_REMOTE_LOCK, locked)
                                .putLong(KEY_LAST_SYNC, System.currentTimeMillis())
                                .putBoolean(KEY_CONNECTED, true).apply()
                            sendBroadcast(Intent(ACTION_SYNC).setPackage(packageName))
                        }
                    } catch (_: Exception) { }
                }
                override fun onClosed(webSocket: WebSocket, code: Int, reason: String) = disconnected()
                override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) = disconnected()
            })
        } catch (_: Exception) {
            prefs.edit().putBoolean(KEY_CONNECTED, false).apply()
        }
    }

    private fun disconnected() {
        CompanionSocket.active = null
        getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean(KEY_CONNECTED, false).apply()
        if (reconnect) {
            val delay = (2L shl retry.coerceAtMost(5)).coerceAtMost(60L)
            retry++
            android.os.Handler(mainLooper).postDelayed({ if (reconnect) connectFromSavedPair() }, delay * 1000)
        }
    }

    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            val nm = getSystemService(NotificationManager::class.java)
            nm.createNotificationChannel(NotificationChannel(CHANNEL, "Riwaq sync", NotificationManager.IMPORTANCE_LOW))
        }
    }

    private fun notification(text: String): Notification {
        val pi = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        return NotificationCompat.Builder(this, CHANNEL).setSmallIcon(android.R.drawable.ic_lock_idle_lock)
            .setContentTitle("رِواق — اتصال الكمبيوتر").setContentText(text).setContentIntent(pi).setOngoing(true).build()
    }

    private fun updateNotification(text: String) {
        getSystemService(NotificationManager::class.java).notify(7401, notification(text))
    }

    override fun onDestroy() {
        reconnect = false
        CompanionSocket.active = null
        socket?.close(1000, "service stopped")
        client.dispatcher.executorService.shutdown()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val PREFS = "riwaq_phone"
        const val KEY_PAIR = "pair_json"
        const val KEY_SNAPSHOT = "pc_snapshot"
        const val SNAPSHOT_FILE = "pc_snapshot.json"
        const val KEY_REMOTE_LOCK = "pc_lock_active"
        const val KEY_CONNECTED = "pc_connected"
        const val KEY_LAST_SYNC = "last_sync"
        const val ACTION_SYNC = "org.riwaq.companion.SYNC_UPDATED"
        private const val CHANNEL = "riwaq_sync"

        fun sendEmergencyRequest(context: Context): Boolean {
            return CompanionSocket.active?.send(JSONObject().put("type", "request_emergency").put("at", System.currentTimeMillis()).toString()) == true
        }
    }
}

object CompanionSocket {
    @Volatile var active: WebSocket? = null
}
