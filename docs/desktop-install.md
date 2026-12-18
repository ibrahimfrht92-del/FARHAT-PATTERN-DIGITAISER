# Farahat Pattern Digitizer 1.3.0

## English

### Windows 10 x64

Open `Farahat-Pattern-Digitizer-Setup-x64.exe` when available. The wizard installs under your user profile and offers Start Menu and desktop shortcuts. Python and the processing libraries are bundled. The window uses installed Microsoft Edge or Google Chrome. An unsigned download can trigger Windows SmartScreen. Compare its SHA-256 with the release manifest and follow your organisation’s software policy.

Close the application window before updating or uninstalling. Run the next installer to upgrade. To uninstall, open Apps & Features, select Farahat Pattern Digitizer and choose Uninstall. The local library stays in `%LOCALAPPDATA%\Farahat Pattern Digitizer\library`.

### Linux Mint 22 XFCE x64

Open `farahat-pattern-digitizer_1.3.0_amd64.deb` in the graphical package installer and choose Install Package. Installation uses the system package manager. Open Farahat Pattern Digitizer from the Graphics menu. To add a desktop shortcut, right-click the application in the XFCE menu and choose Add to Desktop if offered. Alternatively copy its launcher from `/usr/share/applications` to the desktop and mark it trusted if XFCE prompts.

The DEB bundles Python. It needs an installed Chromium, Chrome or Edge and the system libraries shown in package details. Offline installation works once these dependencies are present. First-time dependency acquisition may require connectivity or local packages. Run as your regular desktop user. To remove it, use the graphical package manager. The library stays under `${XDG_DATA_HOME:-~/.local/share}/farahat-pattern-digitizer/library`.

### Existing library and backups

1. Before upgrading from V1.2.0, finish current jobs and download the full ZIP from Settings. Keep the old installer and ZIP until you verify the library after upgrading. A source-code ZIP is a separate artifact.
2. Close the desktop application. In Windows choose **Farahat Pattern Digitizer - Restore Library** in Start. In XFCE open **Farahat Pattern Digitizer — Restore Library** from Graphics. The installed app also accepts `--restore`.
3. Select the exported ZIP and confirm activation. The app validates SQLite and the photo assets before switching. Existing data moves to a dated `library-before-restore-…` directory next to the active library.
4. Reopen the app and inspect several patterns, original photos, camera profiles and version histories. Keep backups in a separate location. Download backups while idle from Settings.

Use the **Getting started** guide on the home screen. For mobile upload, put phone and workstation on the same trusted Wi‑Fi, enter the workstation’s private IPv4 in New Digitization and scan the QR code. Private firewall access to TCP 8732 may be needed. Revoke the link after use. Avoid port forwarding. Check `startup.log` alongside the library if startup fails. Close the dedicated window to stop the backend.

## العربية

### التثبيت على ويندوز 10 ‏64 بت

افتح `Farahat-Pattern-Digitizer-Setup-x64.exe` عند توفره. يتيح المعالج اختصار قائمة ابدأ واختصار سطح المكتب. يتضمن المثبّت بايثون ومكتبات المعالجة ويستخدم Edge أو Chrome المثبّت لفتح نافذة مخصصة. قد يعرض ويندوز تحذير SmartScreen للملف غير الموقّع. طابق بصمة SHA-256 مع ملف الإصدار واتبع سياسة تثبيت البرامج لديك.

أغلق نافذة التطبيق قبل الترقية أو الإزالة. شغّل المثبّت الجديد للترقية. للإزالة استخدم «التطبيقات والميزات». تبقى المكتبة في `%LOCALAPPDATA%\Farahat Pattern Digitizer\library`.

### التثبيت على لينكس منت 22 ‏XFCE ‏64 بت

افتح `farahat-pattern-digitizer_1.3.0_amd64.deb` في مثبّت الحزم الرسومي واختر التثبيت. شغّل **فرحات لرقمنة الاسطمبات** من قائمة الرسومات. لإنشاء اختصار على سطح المكتب استخدم القائمة السياقية للتطبيق إن أتاحت ذلك، أو انسخ ملف الاختصار من `/usr/share/applications` واسمح بتشغيله عند طلب XFCE.

تعمل الحزمة بحساب المستخدم العادي. تتطلب Chromium أو Chrome أو Edge وبعض المكتبات الموضّحة في تفاصيل الحزمة. يمكن التثبيت دون اتصال إذا كانت هذه الاعتماديات مثبتة. تظل البيانات بعد الإزالة في مجلد `~/.local/share/farahat-pattern-digitizer/library` أو المسار المحدد في `XDG_DATA_HOME`.

### الترحيل والاستعادة

1. قبل الترقية من V1.2.0، انتظر انتهاء المعالجة ونزّل النسخة الاحتياطية الكاملة من «الإعدادات». احتفظ بالمثبّت السابق والنسخة الاحتياطية حتى تتحقق من فتح المكتبة بعد الترقية.
2. أغلق التطبيق. اختر «استعادة مكتبة أو ترحيلها» من قائمة الرسومات في لينكس، أو «Farahat Pattern Digitizer - Restore Library» من قائمة ابدأ في ويندوز.
3. اختر ملف ZIP ووافق على تفعيله. يُفحص الملف وقاعدة البيانات والصور قبل التبديل. تُنقل المكتبة الحالية إلى مجلد مؤرخ بجانب المكتبة المستعادة.
4. أعد فتح التطبيق وافحص الصور الأصلية والبَاترونات وملفات المعايرة وسجل النسخ. احفظ نسخة احتياطية في موقع منفصل.

افتح دليل «بدء الاستخدام» واختر العربية من الشريط العلوي. لرفع الصور من الهاتف، وصّل الجهازين بنفس شبكة Wi-Fi موثوقة. في «رقمنة جديدة» أدخل عنوان IPv4 المحلي للحاسوب وامسح رمز QR المؤقت. اسمح بالمنفذ TCP 8732 للشبكة الخاصة إذا طلب جدار الحماية. ألغِ الرابط بعد الرفع. عند تعذر التشغيل افحص `startup.log` الموجود بجوار مجلد المكتبة.
