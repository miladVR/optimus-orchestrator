<p align="center">
  <img src="assets/optimus-icon.png" alt="Optimus Orchestrator emblem" width="180" />
</p>

# اپتیموس نسخه ۲
اپتیموس هسته‌ای برای برنامه‌ریزی و انتخاب ترکیب ابزارهای هوش مصنوعی با درنظرگرفتن کیفیت، هزینه، زمان، امنیت و حریم خصوصی است.

## اجرای نمونه
```bash
git clone https://github.com/miladVR/optimus-orchestrator.git
cd optimus-orchestrator
python -m core compose examples/composition-demo.json
python -m unittest discover -s tests
```
نمونه کاملاً مصنوعی است و هیچ سرویس خارجی را اجرا نمی‌کند. Python 3.10 به بالا کافی است.

## استفاده در عامل هوش مصنوعی
مخزن را باز کنید و بنویسید: «اپتیموس، این پروژه را اجرا کن. ابتدا AGENTS.md و skills/optimus-orchestrator/SKILL.md را بخوان و مسیر کم‌هزینه و باکیفیت را انتخاب کن.» در محیط‌های دارای قابلیت نصب اسکیل، پوشه‌های چهار اسکیل اصلی را طبق روش همان محیط وارد کنید.

فهرست ابزارها فقط مرجع است؛ به معنی نصب، آزمایش کامل یا دسترسی به آنها نیست. داده‌های واقعی و هزینه‌ها را خودتان تأیید کنید. کلیدها و سوابق خصوصی را هرگز در مخزن عمومی ثبت نکنید. این پروژه برنامه‌ریز است، نه سرویس خودمختار دائمی.

[English](README.md) · [امنیت](SECURITY.md) · [مشارکت](CONTRIBUTING.md)

اگر پروژه برای شما مفید بود، با Star از توسعه آن حمایت کنید.

برای نگهداری شواهد اختصاصی، فایل‌های registry را در private/registry کپی کنید و متغیر محیطی OPTIMUS_DATA_DIR را برابر private قرار دهید تا برنامه از نسخه خصوصی بخواند. فایل‌های خصوصی را در Git ثبت نکنید.
