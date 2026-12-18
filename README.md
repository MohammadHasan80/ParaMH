<div align="center">

<img src="docs/images/banner.png" alt="ParaMH — پارامتریک‌ساز" width="100%"/>

# ParaMH — پارامتریک‌ساز

**پلاگین پارامتریک‌ساز برای راینو و گرس‌هاپر · ژنراتور دیوار موجی پارامتریک (دکور چوبی لایه‌ای)**

[![Release](https://img.shields.io/badge/version-2.0.0-6EE7B7?style=flat-square)](https://github.com/MohammadHasan80/ParaMH/releases)
[![Rhino](https://img.shields.io/badge/Rhino-6%20%7C%207%20%7C%208-0E3B2E?style=flat-square)](https://www.rhino3d.com)
[![Grasshopper](https://img.shields.io/badge/Grasshopper-Native%20Components-0E3B2E?style=flat-square)](https://www.grasshopper3d.com)
[![License](https://img.shields.io/badge/license-MIT-6EE7B7?style=flat-square)](LICENSE)

**[دانلود آخرین نسخه](https://github.com/MohammadHasan80/ParaMH/releases/latest)** · **[آموزش نصب](#install)** · **[پارامترها](#params)** · **[English](#english)**

</div>

---

## معرفی

**ParaMH (پارامتریک‌ساز)** یک پلاگین متن‌باز برای معماران و طراحان است که با یک اجرای ساده، یک **داشبورد پارامتریک کامل** داخل گرس‌هاپر می‌سازد؛ بدون نیاز به نصب هیچ افزونهٔ جانبی، بدون فایل آمادهٔ مرموز — همه‌چیز با اجزای بومی گرس‌هاپر ساخته می‌شود و کاملاً قابل ویرایش است.

از نسخهٔ **۲٫۰** ژنراتور به **دیوار موجی پارامتریک** تغییر کرد: همان طرح‌های دکور چوبی لایه‌ای که در پوسترها و دیوارکوب‌های پارامتریک می‌بینید. لایه‌های افقی موج‌دار روی هم سوار می‌شوند، موج‌ها به‌صورت مورب بین لایه‌ها جریان پیدا می‌کنند و وسط پنل برجسته می‌شود — همه با حرکت دادن اسلایدرها، به‌صورت زنده.

<img src="docs/images/dashboard-preview.png" alt="پیش‌نمایش داشبورد ParaMH" width="100%"/>

> تصویر بالا پیش‌نمایش سبک داشبوردی است که نصب‌کنندهٔ ParaMH برای شما می‌سازد.

### چه چیزهایی می‌سازد؟

| خروجی | توضیح |
| --- | --- |
| **سطح موجی (Loft)** | لوف پیوسته از لایه‌های افقی موج‌دار — شبیه دکور چوبی پارامتریک دیوار |
| **منحنی هر لایه** | خم موج‌دار هر لایه؛ مناسب نقشه‌بری برای برش لیزر / CNC |
| **شاخص‌های تحلیل** | تعداد لایه‌ها و بیشترین عمق موج، به‌صورت زنده |

---

## <a name="install"></a>آموزش نصب و فعال‌سازی

برای شروع کار با پارامتریک‌ساز، فقط **سه قدم ساده** داریم:

### قدم ۰ — پیش‌نیازها

- **Rhinoceros نسخه ۶، ۷ یا ۸** (ویندوز یا مک)
- بدون هیچ پیش‌نیاز دیگر! ParaMH فقط از اجزای بومی گرس‌هاپر استفاده می‌کند و به Lunchbox / Pufferfish / هیچ افزونهٔ دیگری نیاز ندارد.

### قدم ۱ — دانلود پلاگین

به صفحهٔ [Releases](https://github.com/MohammadHasan80/ParaMH/releases/latest) بروید و از آخرین نسخه، فایل **`ParaMH_Installer.py`** را دانلود کنید
(یا کل بستهٔ `ParaMH_v2.0.0.zip` را دانلود و استخراج کنید).

### قدم ۲ — اجرای نصب‌کننده در راینو

فایل `ParaMH_Installer.py` را **بکشید و روی پنجرهٔ راینو رها کنید (Drag & Drop)**،

یا در خط فرمان راینو دستور زیر را تایپ کنید و فایل دانلودشده را انتخاب کنید:

```text
RunPythonScript
```

اسکریپت به‌صورت خودکار:

1. گرس‌هاپر را باز می‌کند؛
2. داشبورد پارامتریک ParaMH را با تمام اسلایدرها، گروه‌ها و رنگ‌بندی می‌سازد؛
3. فایل **`ParaMH.gh`** را در پوشهٔ `ParaMH` روی **دسکتاپ** ذخیره می‌کند؛
4. داشبورد را روی بوم گرس‌هاپر باز می‌کند.

> پیام‌های پیشرفت کار در خط فرمان راینو (`ParaMH :: ...`) نمایش داده می‌شود.

### قدم ۳ — باز کردن فایل در گرس‌هاپر (دفعات بعد)

اگر باز شدن خودکار انجام نشد (یا هر بار دیگر که خواستید پلاگین را اجرا کنید)، دقیقاً مثل ویدیوی آموزشی:

**قدم ۱ از ۳ — گرس‌هاپر را باز کنید:** در خط فرمان بالای صفحهٔ راینو، دستور `Grasshopper` را تایپ کنید و Enter بزنید.

**قدم ۲ از ۳ — به منوی فایل بروید:** وقتی پنجرهٔ گرس‌هاپر باز شد، از منوی **File** گزینهٔ **Open Document** را بزنید.

**قدم ۳ از ۳ — فایل را باز کنید:** فایل `ParaMH.gh` را از پوشهٔ `ParaMH` روی دسکتاپ انتخاب کنید و روی **Open** بزنید.

### ✅ آماده‌ست!

حالا اسلایدرهای گروه **«ورودی و تنظیمات»** را حرکت دهید و دیوار موجی را زنده ببینید. اگر این پنجره را ببندید، برای دفعهٔ بعد فقط کافی است قدم‌های ۱ تا ۳ بالا را تکرار کنید.

> **نکته:** اسلایدرهای کوچکِ گروه «موتور ریاضی موج» (با نام‌های `1`، `pi` و `2pi`) ثابت‌های سیستمی هستند؛ تغییرشان ندهید.

---

## <a name="params"></a>پارامترها

| اسلایدر | بازه | پیش‌فرض | اثر |
| --- | --- | --- | --- |
| تعداد لایه‌ها | ۸ تا ۸۰ | ۴۰ | تعداد لایه‌های افقی دیوار |
| ارتفاع پنل (متر) | ۰٫۴ تا ۲٫۵ | ۱٫۸ | ارتفاع کل دیوار |
| عرض پنل (متر) | ۰٫۴ تا ۳٫۰ | ۱٫۲ | طول افقی دیوار |
| عمق موج (متر) | ۰٫۰۱ تا ۰٫۴۵ | ۰٫۱۶ | بیشترین برجستگی موج به سمت بیرون |
| تعداد موج‌ها | ۱ تا ۱۲ | ۵ | چند موج کامل در عرض پنل |
| جابجایی فاز لایه‌ها | −۱٫۵ تا ۱٫۵ | ۰٫۴۵ | جریان مورب موج بین لایه‌های بالایی/پایینی |
| نقاط هر لایه | ۱۲ تا ۱۲۰ | ۶۰ | نرمی و دقت منحنی هر لایه |
| برآمدگی میانی | ۰ تا ۱ | ۱ | برجستگی وسط پنل (۰ = موج یکنواخت) |

**دستور ساخت داشبورد (خلاصهٔ فنی):** `Series` (شمارش لایه‌ها) → `Partition List / Division / Multiplication / Sine` (موتور موج + پوش برآمدگی) → `Construct Domain / Range` (نمونه‌برداری عرض پنل) → `Addition / Sine` (پروفایل موج هر نقطه) → `Construct Point` (مختصات نقاط) → `Interpolate` (منحنی هر لایه) → `Loft` (سطح موجی نهایی).

---

## سوالات متداول

**۱) اجرا با خطا مواجه شد؛ چه کنم؟**
پیام خطا در خط فرمان راینو می‌آید (`ParaMH :: ...`). مطمئن شوید Rhino/Grasshopper به‌روز است و در RHINO 8 از مسیر `RunPythonScript` اجرا کنید. خطای «No module named rhinoscriptutility» مربوط به نسخهٔ ۱٫۰٫۰ (از ۱٫۰٫۱ برطرف شد) و خطای «GH_Group» مربوط به نسخهٔ ۱٫۰٫۱ و ۱٫۰٫۲ نیستند — آخرین نسخه همیشه همهٔ اصلاحات را دارد. اگر خطا باقی ماند، متن کامل پیام را همراه با نسخهٔ راینو به‌صورت [Issue](https://github.com/MohammadHasan80/ParaMH/issues) گزارش کنید.

**۲) فایل `ParaMH.gh` کجا ذخیره می‌شود؟**
روی دسکتاپ در پوشهٔ `ParaMH`. اگر دسکتاپ در دسترس نبود، پوشهٔ خانگی کاربر استفاده می‌شود.

**۳) باز شدن خودکار انجام نشد.**
مشکلی نیست — مراحل دستی (قدم ۳ بالا) همیشه کار می‌کند.

**۴) می‌خواهم تعریف را ویرایش کنم یا بخشی را حذف کنم.**
همهٔ اجزا با کامپوننت‌های بومی گرس‌هاپر ساخته شده‌اند؛ آزادانه سیم‌ها را قطع/وصل کنید، اسلایدر اضافه کنید یا بخش‌ها را پاک کنید. برای داشبورد تازه، دوباره نصب‌کننده را اجرا کنید.

**۵) روی مک هم کار می‌کند؟**
بله؛ Rhino 6/7/8 مک از Python و Grasshopper پشتیبانی می‌کند و همین اسکریپت اجرا می‌شود (فقط مسیر ذخیره ممکن است متفاوت باشد).

---

## ساختار مخزن

```text
ParaMH/
├── ParaMH_Installer.py        ← نصب‌کنندهٔ پلاگین (همین فایل اجرا می‌شود)
├── README.md                  ← همین راهنما
├── LICENSE                    ← لایسنس MIT
└── docs/
    ├── install-guide-fa.md    ← راهنمای نصب تفصیلی (فارسی)
    ├── install-guide-en.md    ← نصب گام‌به‌گام (انگلیسی)
    └── images/                ← بنر و پیش‌نمایش داشبورد
```

## لایسنس و اعتبارها

این پروژه تحت **لایسنس MIT** منتشر شده است — آزادانه استفاده، ویرایش و بازنشر کنید.

ایدهٔ «پارامتریک‌ساز با سه قدم نصب ساده» برگرفته از سبک آموزش‌های فارسی معماری پارامتریک (مانند ویدیوی آموزشی Jahaneon Design Studio) است. ParaMH هیچ کد یا فایلی از آن آموزش را کپی نمی‌کند و کاملاً از صفر با SDK بومی گرس‌هاپر نوشته شده است.

---

<div dir="ltr" align="left">

## <a name="english"></a>English

**ParaMH** is a free and open-source *parametric maker* plugin for Rhino / Grasshopper. Run the installer once and it builds a complete parametric dashboard on the Grasshopper canvas — a **parametric wave-wall generator** (layered wooden-decor style): horizontal wavy layers stack into a flowing relief surface, driven by Persian-labelled sliders, plus live readouts. Everything is built **from native Grasshopper components only** (no plugins required) and stays fully editable.

### Installation (3 simple steps)

1. **Download** — Grab `ParaMH_Installer.py` from the [latest release](https://github.com/MohammadHasan80/ParaMH/releases/latest).
2. **Run in Rhino** — Drag & drop the `.py` file onto the Rhino window, or type `RunPythonScript` and pick the file. The script opens Grasshopper, builds the dashboard, saves `ParaMH.gh` into a `ParaMH` folder on your **Desktop** and opens it on the canvas.
3. **Open any time** — Reopen later exactly like the classic workflow: type `Grasshopper` in the Rhino command line → **File > Open Document** → select `ParaMH.gh` → **Open**.

### Requirements

Rhino 6 / 7 / 8 (Windows or macOS). No third-party plugins needed.

### Parameters

| Slider | Range | Default | Effect |
| --- | --- | --- | --- |
| Layers | 8–80 | 40 | Number of horizontal layers |
| Panel height | 0.4–2.5 m | 1.8 | Total wall height |
| Panel width | 0.4–3.0 m | 1.2 | Horizontal wall length |
| Wave depth | 0.01–0.45 m | 0.16 | Maximum wave relief towards the room |
| Wave count | 1–12 | 5 | Full waves across the panel width |
| Phase shift | −1.5–1.5 | 0.45 | Diagonal flow of the wave across layers |
| Points per layer | 12–120 | 60 | Smoothness/resolution of each layer curve |
| Center bulge | 0–1 | 1 | Bulge of the panel middle (0 = uniform waves) |

### Recipe (technical summary)

`Series` (layer count) → `Partition List / Division / Multiplication / Sine` (wave engine + bulge envelope) → `Construct Domain / Range` (width sampling) → `Addition / Sine` (per-point wave profile) → `Construct Point` (point coordinates) → `Interpolate` (per-layer curve) → `Loft` (final wave surface).

### Notes

- The tiny sliders named `1`, `pi` and `2pi` inside the wave-engine group are **system constants** — do not touch them.
- If the auto-open step fails on your setup, the manual `File > Open Document` flow always works.
- Please report bugs with your Rhino version via [Issues](https://github.com/MohammadHasan80/ParaMH/issues).

**License:** MIT — see [LICENSE](LICENSE). Inspired by Persian parametric-design tutorials (e.g. the Jahaneon Design Studio install video); all code is original, written from scratch on the native Grasshopper SDK.

</div>
