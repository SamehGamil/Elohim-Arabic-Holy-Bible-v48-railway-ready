# رُوحٌ وَحَيَاةٌ — Railway-ready package

هذه الحزمة مهيأة للنشر على Railway مباشرة من GitHub.

## أهم ما تم تجهيزه
- Flask + Gunicorn production start
- railway.json لتحديد Railpack و Start Command
- دعم اختياري لقاعدة البيانات عبر `BIBLE_DB_PATH` أو `RAILWAY_VOLUME_MOUNT_PATH`
- `/healthz` للتحقق من جاهزية الخدمة
- تنظيف ملفات Render/Datasette القديمة

## Start Command
`gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`

## ملاحظة عن SQLite
إذا كانت القاعدة للقراءة فقط كما هو الوضع الحالي، فيمكن إبقاؤها داخل المستودع.
إذا رغبت لاحقًا في تحديثها داخل Railway، اربط Volume وحدد `BIBLE_DB_PATH=/app/data/SVDONG.SQLite3`.
