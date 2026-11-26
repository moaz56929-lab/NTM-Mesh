# أوامر مكتبة NTM

- `ntm-mesh version`: الإصدار.
- `ntm-mesh versions`: إصدار المكتبة والنواة والفروع.
- `ntm-mesh version-details`: تفاصيل المكونات.
- `ntm-mesh core-status`: حالة الفروع المسجلة.
- `ntm-mesh commands`: قائمة الأوامر.

أداة إدارة السيرفر منفصلة باسم `ntm-control` وتوجد داخل مجلد السيرفر، وتشمل start/stop/status/restart وconfig validate وsecurity status وdiagnostics وnode inspect وbackup/restore.

- `ntm-mesh join` — طلب انضمام بتوكن مؤقت (اتصال صادر فقط).
- `ntm-mesh run` — تشغيل العقدة (TLS متبادل، DNS محلي، مزامنة، حفظ أحداث).
- `ntm-mesh status` — حالة العقدة المحلية.
- `ntm-mesh dns-setup` — أوامر ضبط DNS الخاص لنظامك.
