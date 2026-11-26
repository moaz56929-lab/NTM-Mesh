# دليل NTM Library بالعربية

## 1. التثبيت
يحتاج Python 3.12 أو أحدث. من مجلد المكتبة:
```bash
python -m pip install .
```

## 2. مكونات المكتبة
- `NTM`: Core lifecycle لإدارة الفروع.
- `Branch`: واجهة الفرع.
- `CommunicationBranch`: عميل HTTP غير متزامن.
- `MeshClient`: Heartbeat وresolve وmessages.
- `NTMResolver`: resolver على مستوى التطبيق فقط.
- `EnrollmentForm`: نموذج Python لإرسال طلب تسجيل وتوقيع تحدي Ed25519.

## 3. نموذج تسجيل عقدة
عدّل `examples/enroll_node.py`، املأ:
- server_url
- name
- internal_address
- server_type
- proposed_domain
- requested_permissions
- identity_file

ثم:
```bash
python examples/enroll_node.py
```
يلزم HTTPS باستثناء localhost. يقوم النموذج بتوليد هوية محلية، إرسال enrollment request، توقيع التحدي، والتحقق من نتيجة الخادم. الطلب يبقى Pending حتى موافقة المدير. لا ينفذ ربطًا شبكيًا أو تغييرات على النظام.

## 4. أمان الهوية
ملف الهوية الخاص لا يُستبدل إذا كان موجودًا. ينشأ بصلاحيات 0600، ومجلده 0700 على الأنظمة التي تدعم ذلك. احتفظ بنسخة آمنة؛ لا ترسله ولا تضعه في Git. يجب أن يكون الخادم الموثوق معروفًا قبل إرسال الطلب.

## 5. حدود الإصدار
المكتبة لا تنفذ remote shell أو jobs أو OS DNS أو firewall أو WireGuard. اتصالات HTTP تتطلب HTTPS بعيدًا عن loopback، وتتحقق من شهادات TLS بشكل افتراضي.


## 4. الانضمام للشبكة وتشغيل العقدة (v0.3)
```bash
ntm-mesh join --server https://CONTROLLER --token ntmenroll_XXXX --name my-node --advertise-host 10.0.0.12
# بعد موافقة المسؤول من لوحة التحكم:
ntm-mesh run            # يشغّل الاتصالات + DNS المحلي + المزامنة + حفظ الأحداث
ntm-mesh status         # حالة العقدة والـ Dataset
ntm-mesh dns-setup      # يطبع أوامر ضبط split-DNS (لا يغيّر شيئًا بنفسه)
```
المفاتيح الخاصة تُولَّد محليًا ولا تُرسل. التوكن المؤقت يُستخدم مرة واحدة فقط لإرسال الطلب.
