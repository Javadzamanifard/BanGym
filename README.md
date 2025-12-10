# Ban Gym - سیستم مدیریت باشگاه ورزشی

## 🏋️ درباره پروژه
سیستم کامل مدیریت باشگاه ورزشی Ban Gym با قابلیت‌های اشتراک‌بندی، مدیریت مربیان، پرداخت آنلاین و ارسال پیامک. این پروژه با استفاده از Django و فناوری‌های مدرن توسعه داده شده است.

## ✨ ویژگی‌ها
- 📅 **سیستم اشتراک‌بندی**: مدیریت پلن‌های مختلف اشتراک (ماهانه، سه ماهه، شش ماهه، یک ساله)
- 💳 **پرداخت آنلاین**: پشتیبانی از درگاه پرداخت زرین‌پال
- 👨‍🏫 **مدیریت مربیان**: ثبت اطلاعات، تخصص و نرخ‌های مربیان
- 📊 **سیستم بدهکاران**: مدیریت عضویت‌های با تاخیر و کارمزد روزانه
- 📱 **ارسال پیامک**: ارسال یادآوری‌ها و اعلان‌های مهم
- 🎨 **رابط کاربری زیبا**: طراحی مدرن و واکنش‌گرا
- 🌐 **تقویم جلالی**: پشتیبانی کامل از تاریخ شمسی
- 💰 **واحد پولی تومان**: استفاده از تومان به عنوان واحد پول

## 🔧 فناوری‌های استفاده شده
- **Python 3.x**
- **Django 6.0**
- **Mysql** (یا SQLite برای توسعه)
- **django-jalali**: پشتیبانی تاریخ جلالی
- **ZarinPal**: درگاه پرداخت آنلاین
- **CKEditor**: ویرایشگر متن پیشرفته
- **Bootstrap**: طراحی رابط کاربری

## 📦 نصب و راه‌اندازی

### 1. کلون کردن پروژه
```bash
git clone https://github.com/Javadzamanifard/ban-gym.git
cd ban-gym
2. ایجاد محیط مجازی
python -m venv venv
source venv/bin/activate  # Linux/Mac
# یا
venv\Scripts\activate  # Windows

3. نصب وابستگی‌ها

pip install -r requirements.txt

4. تنظیمات محیط
SECRET_KEY=your_secret_key_here
DEBUG=True
ZARINPAL_MERCHANT=your_merchant_id
ZARINPAL_REQUEST_URL=https://api.zarinpal.com/pg/v4/payment/request.json
ZARINPAL_VERIFY_URL=https://api.zarinpal.com/pg/v4/payment/verify.json
ZARINPAL_STARTPAY=https://www.zarinpal.com/pg/StartPay/

5. اجرای migrations

python manage.py makemigrations
python manage.py migrate

6. ایجاد کاربر ادمین
python manage.py createsuperuser
7. اجرای سرور

python manage.py runserver
🚀 نحوه استفاده
به آدرس http://127.0.0.1:8000 مراجعه کنید
برای دسترسی به پنل مدیریت: http://127.0.0.1:8000/admin
کاربران می‌توانند پلن‌های اشتراک را مشاهده و خریداری کنند
سیستم پرداخت به صورت خودکار اشتراک را فعال می‌کند
📁 ساختار پروژه

ban-gym/
├── gym/                 # اپلیکیشن اصلی باشگاه
│   ├── models.py        # مدل‌های داده
│   ├── views.py         # ویوهای صفحات
│   ├── urls.py          # URL های اپلیکیشن
│   └── services.py      # سرویس‌های کمکی (مثل پیامک)
├── payment/             # اپلیکیشن پرداخت
│   ├── models.py        # مدل‌های پرداخت
│   ├── views.py         # ویوهای پرداخت
│   └── urls.py          # URL های پرداخت
├── accounts/            # مدیریت کاربران
├── static/              # فایل‌های استاتیک
├── templates/           # قالب‌های HTML
├── manage.py
├── requirements.txt
└── .env                 # تنظیمات محیط

🔐 مدیریت
ورود به پنل ادمین: http://127.0.0.1:8000/admin
امکان مدیریت کاربران، پلن‌ها، پرداخت‌ها و اشتراک‌ها
امکان تغییر وضعیت پرداخت‌ها به صورت دستی
💡 نکات مهم
تمام تاریخ‌ها به صورت جلالی ذخیره و نمایش داده می‌شوند
سیستم ضد تقلب برای پرداخت‌ها پیاده‌سازی شده است
پشتیبانی از تخفیف‌های درصدی و مبلغی
امکان ارسال یادآوری قبل از پایان اشتراک
🤝 مشارکت
همه نوع مشارکت در توسعه این پروژه مورد استقبال قرار می‌گیرد. برای شروع:

Fork کردن پروژه
ایجاد یک branch جدید (git checkout -b feature/NewFeature)
کامیت تغییرات (git commit -m 'Add some NewFeature')
ارسال تغییرات (git push origin feature/NewFeature)
باز کردن یک Pull Request

📞 تماس
ایمیل: javadzamanii.1374@gmail.com
گیت‌هاب: Javadzamanifard
Made with ❤️ using Django

