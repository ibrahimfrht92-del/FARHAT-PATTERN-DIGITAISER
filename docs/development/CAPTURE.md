# Farhat Capture | تشغيل محلي
C01. Existing mobile Flask/Waitress listener accepts JPEG, PNG and TIFF bytes, checks X-Digest before storing a content-addressed source and queues desktop extraction. QR rotates a ten-minute bearer token. Ordinary HTTP on LAN cannot supply secure camera or service worker APIs. Keep that mode for trusted manual upload only.

For Capture, configure an isolated local TLS endpoint. Example Caddy 2 configuration (replace both addresses with your private laptop IP, reserve it on the router). Do not forward ports or expose the desktop API.

    {
        auto_https disable_redirects
    }
    https://192.168.1.20:8743 {
        bind 192.168.1.20
        tls internal
        reverse_proxy 127.0.0.1:8733
    }

Run caddy run --config Caddyfile --adapter caddyfile. Allow TCP 8743 on trusted LAN only. Use a managed trusted IP certificate or securely transfer only the public local root certificate to the phone, verify its fingerprint independently before installing and remove trust after testing. A trusted root grants broad trust. Never share its private key or bypass TLS warnings. No public DNS or cloud required. Caddy is optional external infrastructure (Apache 2.0), not bundled. Revoke before changing mode.
 
لتشغيل الكاميرا يلزم عنوان ثابت وشهادة HTTPS موثوقة للهاتف. اضبط وكيل Caddy المحلي كما في المثال على عنوان الحاسوب. لا تشارك المفتاح الخاص ولا تتجاوز تحذير الشهادة. تثبيت شهادة جذر يمنحها ثقة واسعة، فتحقق من بصمتها عبر قناة مستقلة. اسمح بالمنفذ 8743 للشبكة الخاصة فقط. لا تعرض واجهة الحاسوب للشبكة. ألغِ الرابط قبل تغيير الوضع.

OpenCV.js/WASM would require a separately verified build exposing objdetect/ArUco and a second runtime on mobile. Use the existing desktop OpenCV dictionary for optional, explicitly enabled transient LAN preview checks instead. No background image transmission. Offline capture must remain manual when board visibility is unknown.

## Start and install | التثبيت

1. Configure HTTPS above once. Start desktop › New digitization. Enter the laptop IPv4 address, then choose **Farhat Capture · HTTPS**. The regular QR opens the previous HTTP file uploader. Test once with the URL ending in /capture/ before sending any private data.
2. Scan the secure QR using the phone camera. Open the default browser. Select Install app or Add to Home Screen where supported. Wait for initial caching and test a reload without Wi-Fi. Keep the same browser profile, address, scheme and port. Browser storage may be evicted. Keep independent originals.
3. Session names, piece labels, device readings and shots stay in IndexedDB on this phone. The desktop receives the file bytes. No camera roll backup is made. The code is held in memory only. After reopening or timeout, generate a new code and paste its complete URL into the app. Revoke from the laptop when done. Do not share the QR.
4. Start the camera and enable level. Use a rear lens where supported. Confirm framing yourself. Turn on preview sharing only on a trusted network. The laptop receives transient reduced JPEG frames and returns existing board IDs. It does not store previews. Single-shot auto requires three consecutive stable checks. Manually inspect paper edges, even if markers are visible. Without ImageCapture select original files. Prefer a native camera file if original resolution is critical.
5. Choose a session and a piece name before shooting. Preview before sending. Retake replaces a pending shot after confirmation. Send one or all pending. If interrupted, reconnect and retry. Retry restarts a file and may repeat a processing job after an acknowledgement loss. Compare receipts on the desktop. SHA-256 confirms receipt only. Check the extraction separately.
6. Caddy is not bundled. Camera access, installation and the availability of ImageCapture, device orientation, exposure, white balance and focus vary by browser. The preview uses rough green-channel thresholds for movement, brightness, saturation and edge contrast. These are warnings, not an optical calibration, automatic lens locking or proof of paper containment. No automatic verification of actual lens, uncropped sensor resolution, optical distortion or physical accuracy.

## تشغيل الهاتف

١. افتح إضافة اسطمبة بعد إعداد HTTPS. اكتب عنوان الحاسوب واختر Farhat Capture · HTTPS. الزر QR العادي للرفع القديم. امسح الرمز من كاميرا الهاتف وافتحه في المتصفح الأساسي ثم اختر التثبيت أو الإضافة إلى الشاشة الرئيسية عند توفرها.

٢. انتظر اكتمال التخزين الأول ثم جرّب الفتح دون الشبكة. حافظ على نفس العنوان والمنفذ والمتصفح. لا تمسح بيانات الموقع قبل نقل الصور. قد يحذف المتصفح البيانات عند نقص المساحة. احتفظ بنسخة مستقلة من الصور المهمة.

٣. أدخل اسم جلسة السيارة والقطعة واضغط فتح الكاميرا ثم تفعيل الميزان. افرد الورق وأظهر اللوح كاملًا. عند تفعيل فحص العلامات يرسل الهاتف معاينات صغيرة مؤقتة للحاسوب. لا تُحفظ هذه المعاينات. افحص حواف الورق بنفسك حتى عند ظهور العلامات كلها. التصوير التلقائي لصورة واحدة يتطلب ثلاث قراءات مستقرة. استخدم ملف الكاميرا الأصلي عند غياب دعم التصوير المباشر أو الحاجة لدقة أعلى.

٤. راجع الصورة قبل إرسالها. إعادة التصوير تستبدل الصورة المعلقة المحددة بعد التأكيد. أرسل منفردًا أو أرسل المعلق بالجلسة. الأسماء وبيانات الجلسات تبقى على الهاتف. بعد الانقطاع أعد المحاولة من بداية الملف. راجع قائمة المعالجة عند ضياع تأكيد الاستلام لتفادي إعادة المعالجة. تطابق البصمة يؤكد وصول البايتات فقط.

٥. الرمز صالح لعشر دقائق من إصداره ولا يُخزّن مع الصور. عند إعادة الفتح الصق الرابط الكامل من رمز جديد. ألغِ الرابط من الحاسوب عند الانتهاء. لا تشارك الرمز. جودة الضوء والحركة والتركيز مؤشرات تقديرية. لا يوجد تحقق مستقل من عدسة الهاتف أو القص داخل الإطار أو دقة الأبعاد.

## Verification | التحقق

From project root after installing desktop requirements, Playwright and Chromium, with CHROMIUM set to its executable and Python backend environment at .venv:

    python tests/capture_browser.py .venv/bin/python
    python tests/capture_pair.py .venv/bin/python
    .venv/bin/python tests/capture_tls.py /path/to/caddy

See [browser log](../extended/capture.log). Debian 13 Chromium, simulated stream and sensor, synthetic markers and local Caddy 2.6.2 only. No field phone yet.

![Pair screen without live token](../extended/pair.png)
![Simulated camera](../extended/capture-en.png)
![Arabic saved receipts](../extended/capture-ar.png)

Additional simulated device checks:

    python tests/capture_safety.py .venv/bin/python
    python tests/capture_auto.py .venv/bin/python

![One shot on generated camera feed, simulated level](../extended/auto.png)
