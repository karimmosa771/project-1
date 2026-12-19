# رفع المشروع وتشغيل GitHub Actions

1. فك الضغط عن `Riwaq_Companion_GitHub.zip` إلى مجلد عادي.
2. داخل المجلد الناتج يجب أن ترى **`.github`** و`android` و`desktop` و`relay` في المستوى نفسه. إذا لم يظهر `.github` في Windows Explorer: View → Show → Hidden items، أو افحصه في PowerShell بـ `Get-ChildItem -Force`.
3. أنشئ مستودع GitHub فارغًا. الأسهل: استخدم GitHub Desktop، اعمل Clone للمستودع إلى جهازك.
4. انسخ **محتويات** مجلد `RiwaqCompanion` إلى جذر المستودع المحلي، وليس المجلد الأب وحده. يجب أن يكون المسار النهائي مثل:
   - `repo/.github/workflows/android.yml`
   - `repo/.github/workflows/desktop.yml`
   - `repo/android/settings.gradle.kts`
   - `repo/desktop/riwaq.py`
5. في GitHub Desktop اختَر Commit to main ثم Push origin.
6. افتح صفحة المستودع على GitHub ثم تبويب **Actions**. سيبدأ بناء Android وWindows بعد الدفع. وافق على تفعيل Actions إذا طلب GitHub ذلك.
7. بعد اكتمال التشغيل الأخضر: افتح run المطلوب وانزل إلى **Artifacts** لتنزيل `riwaq-android-debug` أو `Riwaq-Windows-onedir`.

لا ترفع ملفات `.env` الحقيقية أو `phone-pairing.json`؛ ارفع `.env.example` فقط. إذا فشل Action، افتح الـrun الأحمر، اضغط على الخطوة الحمراء، وانسخ **رسالة الخطأ الحمراء نفسها**.
