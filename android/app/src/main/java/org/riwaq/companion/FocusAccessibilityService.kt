package org.riwaq.companion

import android.accessibilityservice.AccessibilityService
import android.app.AppOpsManager
import android.app.usage.UsageStatsManager
import android.content.Intent
import android.os.Process
import java.time.ZoneId
import android.view.accessibility.AccessibilityEvent
import java.time.LocalDate

/** Best-effort focus overlay. Android can still revoke Accessibility access or force-stop the app. */
class FocusAccessibilityService : AccessibilityService() {
    private var previousPackage: String? = null
    private var previousAt = 0L

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        val pkg = event?.packageName?.toString() ?: return
        val now = System.currentTimeMillis()
        val prefs = getSharedPreferences(SyncService.PREFS, MODE_PRIVATE)
        val day = LocalDate.now().toString()
        if (prefs.getString("usage_day", "") != day) {
            prefs.edit().putString("usage_day", day).putLong("phone_open_ms", 0L).putBoolean(KEY_QUOTA_LOCK, false).apply()
        }
        if (previousAt > 0 && previousPackage != packageName) {
            val elapsed = (now - previousAt).coerceIn(0L, 60_000L)
            val total = prefs.getLong("phone_open_ms", 0L) + elapsed
            prefs.edit().putLong("phone_open_ms", total).apply()
            if (total >= DAILY_OPEN_CAP_MS) prefs.edit().putBoolean(KEY_QUOTA_LOCK, true).apply()
        }
        previousPackage = pkg
        previousAt = now
        refreshUsageStats(prefs, now)
        if (prefs.getLong("phone_open_ms", 0L) >= DAILY_OPEN_CAP_MS) prefs.edit().putBoolean(KEY_QUOTA_LOCK, true).apply()
        val locked = prefs.getBoolean(SyncService.KEY_REMOTE_LOCK, false) || prefs.getBoolean(KEY_QUOTA_LOCK, false)
        if (locked && pkg != packageName) {
            try {
                startActivity(Intent(this, LockActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP))
            } catch (_: Exception) { }
        }
    }

    private fun refreshUsageStats(prefs: android.content.SharedPreferences, now: Long) {
        try {
            val appOps = getSystemService(APP_OPS_SERVICE) as AppOpsManager
            val allowed = appOps.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS, Process.myUid(), packageName) == AppOpsManager.MODE_ALLOWED
            if (!allowed) return
            val start = LocalDate.now().atStartOfDay(ZoneId.systemDefault()).toInstant().toEpochMilli()
            val manager = getSystemService(USAGE_STATS_SERVICE) as UsageStatsManager
            val total = manager.queryUsageStats(UsageStatsManager.INTERVAL_DAILY, start, now)
                .filter { it.packageName != packageName }
                .sumOf { it.totalTimeInForeground }
            if (total > prefs.getLong("phone_open_ms", 0L)) prefs.edit().putLong("phone_open_ms", total).apply()
        } catch (_: Exception) { }
    }

    override fun onInterrupt() { previousAt = 0L; previousPackage = null }
    override fun onServiceConnected() { super.onServiceConnected(); previousAt = System.currentTimeMillis() }

    companion object {
        const val DAILY_OPEN_CAP_MS = 6L * 60L * 60L * 1000L
        const val KEY_QUOTA_LOCK = "phone_quota_lock"
    }
}
