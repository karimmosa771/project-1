package org.riwaq.companion

import android.app.Activity
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay

class LockActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON or WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED or WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON)
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility = (4 or 1024 or 4096 or 512 or 2)
        setContent { LockScreen() }
    }
}

@Composable
private fun LockScreen() {
    val context = LocalContext.current
    val activity = context as? Activity
    val prefs = context.getSharedPreferences(SyncService.PREFS, 0)
    var locked by remember { mutableStateOf(true) }
    var usage by remember { mutableStateOf(prefs.getLong("phone_open_ms", 0L)) }
    var sent by remember { mutableStateOf(false) }
    BackHandler(enabled = true) { /* focus screen stays on top; Android system controls can still end the service */ }
    LaunchedEffect(Unit) {
        while (true) {
            locked = prefs.getBoolean(SyncService.KEY_REMOTE_LOCK, false) || prefs.getBoolean(FocusAccessibilityService.KEY_QUOTA_LOCK, false)
            usage = prefs.getLong("phone_open_ms", 0L)
            if (!locked) activity?.finish()
            delay(1000)
        }
    }
    MaterialTheme(colorScheme = darkColorScheme(primary = Color(0xFF61D8C0), background = Color(0xFF101629), surface = Color(0xFF182238))) {
        Surface(Modifier.fillMaxSize(), color = Color(0xFF101629)) {
            Column(Modifier.fillMaxSize().padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
                Text("رِواق — وقت التركيز", style = MaterialTheme.typography.headlineMedium, color = Color(0xFF61D8C0))
                Spacer(Modifier.height(14.dp))
                Text(if (prefs.getBoolean(SyncService.KEY_REMOTE_LOCK, false)) "جلسة المذاكرة فعّالة حسب الكمبيوتر" else "وصلت لحد الاستخدام اليومي للهاتف", color = Color.White)
                Spacer(Modifier.height(10.dp))
                Text("استخدام اليوم: ${usage / 3_600_000} س ${(usage / 60_000) % 60} د — الحد اليومي 6 ساعات", color = Color.LightGray)
                Spacer(Modifier.height(24.dp))
                Button(onClick = { sent = SyncService.sendEmergencyRequest(context) }, modifier = Modifier.fillMaxWidth()) {
                    Text(if (sent) "تم إرسال الطلب — موافقة الكمبيوتر مطلوبة" else "🚨 طلب وضع الطوارئ من الكمبيوتر")
                }
                Spacer(Modifier.height(12.dp))
                Text("الإعدادات والتغيير من الكمبيوتر فقط. هذا قفل تركيز Android بأفضل جهد؛ يمكن للنظام أو المستخدم إيقاف صلاحية Accessibility.", color = Color(0xFFFFC36B), style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}
