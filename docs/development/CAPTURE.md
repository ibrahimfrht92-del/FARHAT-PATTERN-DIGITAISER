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
