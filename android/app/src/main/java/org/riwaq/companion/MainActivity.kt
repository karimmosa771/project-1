package org.riwaq.companion

import android.Manifest
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.compose.setContent
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions
import org.json.JSONArray
import org.json.JSONObject

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { RiwaqApp() }
    }
}

@Composable
private fun RiwaqApp() {
    val context = LocalContext.current
    val prefs = context.getSharedPreferences(SyncService.PREFS, Context.MODE_PRIVATE)
    var snapshotRaw by remember { mutableStateOf(readSnapshot(context)) }
    var lastSnapshotAt by remember { mutableLongStateOf(prefs.getLong(SyncService.KEY_LAST_SYNC, 0L)) }
    var connected by remember { mutableStateOf(prefs.getBoolean(SyncService.KEY_CONNECTED, false)) }
    var usage by remember { mutableLongStateOf(prefs.getLong("phone_open_ms", 0L)) }
    var pairText by remember { mutableStateOf("") }
    var showAllData by remember { mutableStateOf(false) }
    var lockScreenOpened by remember { mutableStateOf(false) }
    var message by remember { mutableStateOf("اربط الهاتف بمسح رمز QR من الكمبيوتر.") }
    val notificationPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { }
    val scanner = rememberLauncherForActivityResult(ScanContract()) { result ->
        if (result.contents != null) {
            pairText = result.contents
            message = savePair(context, result.contents)
            snapshotRaw = readSnapshot(context)
        }
    }
    LaunchedEffect(Unit) {
        if (Build.VERSION.SDK_INT >= 33 && context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            notificationPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
        if (prefs.getString(SyncService.KEY_PAIR, null) != null) {
            runCatching { ContextCompat.startForegroundService(context, Intent(context, SyncService::class.java)) }
        }
        while (true) {
            val syncedAt = prefs.getLong(SyncService.KEY_LAST_SYNC, 0L)
            if (syncedAt != lastSnapshotAt) { snapshotRaw = readSnapshot(context); lastSnapshotAt = syncedAt }
            connected = prefs.getBoolean(SyncService.KEY_CONNECTED, false)
            usage = prefs.getLong("phone_open_ms", 0L)
            val locked = prefs.getBoolean(SyncService.KEY_REMOTE_LOCK, false) || prefs.getBoolean(FocusAccessibilityService.KEY_QUOTA_LOCK, false)
            if (locked && !lockScreenOpened) {
                lockScreenOpened = true
                context.startActivity(Intent(context, LockActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP))
            } else if (!locked) lockScreenOpened = false
            kotlinx.coroutines.delay(2500)
        }
    }
    val data = remember(snapshotRaw) { runCatching { JSONObject(snapshotRaw).optJSONObject("data") ?: JSONObject() }.getOrDefault(JSONObject()) }
    val settings = data.optJSONObject("settings.json") ?: JSONObject()
    val subjects = settings.optJSONArray("Subjects") ?: JSONArray()
    val today = data.optJSONArray("schedule.json") ?: JSONArray()

    MaterialTheme(colorScheme = darkColorScheme(primary = Color(0xFF61D8C0), background = Color(0xFF101629), surface = Color(0xFF182238))) {
        Scaffold(containerColor = Color(0xFF101629)) { padding ->
            LazyColumn(Modifier.fillMaxSize().padding(padding).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                item { Text("رِواق | مرافق الهاتف", style = MaterialTheme.typography.headlineSmall, color = Color(0xFF61D8C0)) }
                item { Text(if (connected) "● متصل بالكمبيوتر" else "○ غير متصل — ستبقى آخر مزامنة محفوظة", color = if (connected) Color(0xFF65D99B) else Color(0xFFFFC36B)) }
                item { Text("الكمبيوتر هو مصدر الإعدادات. الهاتف يعرضها ولا يغيرها.", color = Color.LightGray) }
                item {
                    Button(onClick = { scanner.launch(ScanOptions().setPrompt("امسح رمز رِواق على الكمبيوتر").setBeepEnabled(false).setOrientationLocked(true)) }, modifier = Modifier.fillMaxWidth()) { Text("📷 مسح QR للربط") }
                }
                item {
                    OutlinedTextField(value = pairText, onValueChange = { pairText = it }, label = { Text("أو الصق نص الربط") }, modifier = Modifier.fillMaxWidth(), minLines = 2)
                    Button(onClick = { message = savePair(context, pairText) }, modifier = Modifier.fillMaxWidth()) { Text("حفظ الربط") }
                    Text(message, color = Color.LightGray)
                }
                item { Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    OutlinedButton(onClick = { context.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)) }, modifier = Modifier.fillMaxWidth()) { Text("تفعيل خدمة قفل التركيز (اختياري)") }
                    OutlinedButton(onClick = { context.startActivity(Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS)) }, modifier = Modifier.fillMaxWidth()) { Text("السماح بمتابعة إجمالي استخدام الهاتف (اختياري)") }
                } }
                item { Text("استخدام الهاتف اليوم: ${usage / 3_600_000} س ${(usage / 60_000) % 60} د / حد أقصى 6 ساعات", color = Color.White) }
                item { Button(onClick = { message = if (SyncService.sendEmergencyRequest(context)) "أُرسل الطلب؛ الموافقة من الكمبيوتر." else "الهاتف غير متصل بالكمبيوتر؛ لم يُرسل الطلب." }, modifier = Modifier.fillMaxWidth()) { Text("🚨 طلب بدء وضع الطوارئ") } }
                item { Text("مواد الكمبيوتر", style = MaterialTheme.typography.titleLarge, color = Color(0xFF61D8C0)) }
                items((0 until subjects.length()).mapNotNull { i -> subjects.optJSONObject(i) }) { subject ->
                    Card(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text(subject.optString("Name", "مادة"), style = MaterialTheme.typography.titleMedium, color = Color.White)
                            Text("مدة الجلسة: ${subject.optInt("Min", 50)} دقيقة", color = Color.LightGray)
                            val url = subject.optString("ReviewUrl", "")
                            if (url.isNotBlank()) TextButton(onClick = { runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } }) { Text("▶ فيديو المراجعة") }
                        }
                    }
                }
                item { Text("الجدول المزامن: ${today.length()} صفوف أسبوعية", color = Color.LightGray) }
                item { TextButton(onClick = { showAllData = !showAllData }) { Text(if (showAllData) "إخفاء ملفات البيانات المزامنة" else "عرض بقية البيانات المزامنة") } }
                items(if (showAllData) data.keys().asSequence().toList().sorted() else emptyList()) { key ->
                    val value = data.opt(key)
                    val rawValue = when (value) {
                        is JSONObject -> value.toString(2)
                        is JSONArray -> value.toString(2)
                        null -> "—"
                        else -> value.toString()
                    }
                    Card(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(12.dp)) {
                            Text(key, color = Color(0xFF61D8C0), style = MaterialTheme.typography.titleSmall)
                            Text(if (rawValue.length > 8000) rawValue.take(8000) + "… [معروض جزء من الملف]" else rawValue, color = Color.LightGray, style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
                item { Text("وضع القفل هنا أفضل جهد باستخدام Accessibility؛ Android العادي لا يمنع إيقاف التطبيق أو تغيير أذوناته.", color = Color(0xFFFFC36B), style = MaterialTheme.typography.bodySmall) }
            }
        }
    }
}

private fun readSnapshot(context: Context): String = runCatching { java.io.File(context.filesDir, SyncService.SNAPSHOT_FILE).readText(Charsets.UTF_8) }.getOrDefault("")

private fun savePair(context: Context, raw: String): String {
    return try {
        val pair = JSONObject(raw.trim())
        val relay = pair.getString("relay_url")
        val id = pair.getString("device_id")
        val key = pair.getString("token")
        require(relay.startsWith("wss://") || relay.startsWith("ws://"))
        require(id.length >= 32 && key.length >= 32)
        context.getSharedPreferences(SyncService.PREFS, Context.MODE_PRIVATE).edit()
            .putString(SyncService.KEY_PAIR, pair.toString()).putBoolean(SyncService.KEY_CONNECTED, false).apply()
        ContextCompat.startForegroundService(context, Intent(context, SyncService::class.java))
        "تم حفظ الرمز. اتصال الهاتف ينتظر الكمبيوتر والخادم."
    } catch (_: Exception) { "تعذر قراءة رمز الربط؛ امسح QR من شاشة ربط الهاتف على الكمبيوتر." }
}
