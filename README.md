<div align="center">

<img src="docs/images/banner.png" alt="ParaMH — پارامتریک‌ساز" width="100%"/>

# ParaMH — پارامتریک‌ساز

**پلاگین پارامتریک‌ساز برای راینو و گرس‌هاپر · ژنراتور برج پیچشی + نمای پنلی**

[![Release](https://img.shields.io/badge/version-1.0.1-6EE7B7?style=flat-square)](https://github.com/MohammadHasan80/ParaMH/releases)
[![Rhino](https://img.shields.io/badge/Rhino-6%20%7C%207%20%7C%208-0E3B2E?style=flat-square)](https://www.rhino3d.com)
[![Grasshopper](https://img.shields.io/badge/Grasshopper-Native%20Components-0E3B2E?style=flat-square)](https://www.grasshopper3d.com)
[![License](https://img.shields.io/badge/license-MIT-6EE7B7?style=flat-square)](LICENSE)

**[دانلود آخرین نسخه](https://github.com/MohammadHasan80/ParaMH/releases/latest)** · **[آموزش نصب](#install)** · **[پارامترها](#params)** · **[English](#english)**

</div>

---

## معرفی

**ParaMH (پارامتریک‌ساز)** یک پلاگین متن‌باز برای معماران و طراحان است که با یک اجرای ساده، یک **داشبورد پارامتریک کامل** داخل گرس‌هاپر می‌سازد؛ بدون نیاز به نصب هیچ افزونهٔ جانبی، بدون فایل آمادهٔ مرموز — همه‌چیز با اجزای بومی گرس‌هاپر ساخته می‌شود و کاملاً قابل ویرایش است.

با حرکت دادن اسلایدرها، یک **برج پیچشی (Twisted Tower)** با نمای پنلی، دال طبقات و قوطی‌های نما به‌صورت زنده در محیط راینو به‌روز می‌شود و دو شاخص تحلیلی (ارتفاع کل و تعداد کل پنل‌ها) همیشه جلوی چشم شماست.

<img src="docs/images/dashboard-preview.png" alt="پیش‌نمایش داشبورد ParaMH" width="100%"/>

> تصویر بالا پیش‌نمایش داشبوردی است که نصب‌کنندهٔ ParaMH برای شما می‌سازد.

### چه چیزهایی می‌سازد؟

| خروجی | توضیح |
| --- | --- |
| **پوستهٔ برج** | لوف پیوستهٔ طبقات از پایین تا بالا با پیچش و باریک‌شدگی تدریجی |
| **دال طبقات** | پلتفرم افقی هر طبقه با ضخامت قابل تنظیم |
| **قوطی‌های نما** | خطوط عمودی تقسیم‌کنندهٔ نما بین طبقات متوالی (سبک کف‌سازی پارامتریک) |
| **شاخص‌های تحلیل** | ارتفاع کل برج و تعداد کل پنل‌های نما به‌صورت زنده |

---

## <a name="install"></a>آموزش نصب و فعال‌سازی

برای شروع کار با پارامتریک‌ساز، فقط **سه قدم ساده** داریم:

### قدم ۰ — پیش‌نیازها

- **Rhinoceros نسخه ۶، ۷ یا ۸** (ویندوز یا مک)
- بدون هیچ پیش‌نیاز دیگر! ParaMH فقط از اجزای بومی گرس‌هاپر استفاده می‌کند و به Lunchbox / Pufferfish / هیچ افزونهٔ دیگری نیاز ندارد.

### قدم ۱ — دانلود پلاگین

به صفحهٔ [Releases](https://github.com/MohammadHasan80/ParaMH/releases/latest) بروید و از آخرین نسخه، فایل **`ParaMH_Installer.py`** را دانلود کنید
(یا کل بستهٔ `ParaMH_v1.0.1.zip` را دانلود و استخراج کنید).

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

حالا اسلایدرهای گروه **«ورودی و تنظیمات»** را حرکت دهید و برج، نما و دال‌ها را زنده ببینید. اگر این پنجره را ببندید، برای دفعهٔ بعد فقط کافی است قدم‌های ۱ تا ۳ بالا را تکرار کنید.

> **نکته:** اسلایدرهای کوچکِ پایین گروه «هندسه و مدل‌سازی» (با نام‌های `1`، `-1`، `0` و `pi/180`) ثابت‌های سیستمی هستند؛ تغییرشان ندهید.

---

## <a name="params"></a>پارامترها

| اسلایدر | بازه | پیش‌فرض | اثر |
| --- | --- | --- | --- |
| تعداد طبقات | ۴ تا ۶۰ | ۱۸ | تعداد سطوح برج |
| ارتفاع هر طبقه | ۳٫۰ تا ۴٫۵ متر | ۳٫۴ | فاصلهٔ کف تا کف طبقات |
| عرض پایه (متر) | ۱۴ تا ۴۰ | ۲۲ | طول ضلع اول پلان پایه |
| عمق پایه (متر) | ۱۴ تا ۴۰ | ۲۲ | طول ضلع دوم پلان پایه |
| میزان پیچش (درجه) | −۱۸۰ تا ۱۸۰ | ۶۰ | کل پیچش برج از پایین به بالا |
| میزان باریک‌شدگی | ۰ تا ۰٫۸ | ۰٫۲۵ | نسبت کاهش مقطع در بام |
| تعداد پنل هر طبقه | ۶ تا ۴۰ | ۱۴ | تراکم قوطی‌های عمودی نما |
| ضخامت دال (متر) | ۰٫۲ تا ۱٫۵ | ۰٫۵ | ضخامت دال هر طبقه |

**دستور ساخت داشبورد (خلاصهٔ فنی):** `Range` → `Multiplication / Negative / Addition` (پروفایل باریک‌شدگی) → `Rectangle` (پلان هر طبقه) → `Rotate` (پیچش) → `Move` (انباشت) → `Loft` (پوسته) + `Extrude` (دال) + `Divide Curve / Shift List / Line` (قوطی‌های نما).

---

## سوالات متداول

**۱) اجرا با خطا مواجه شد؛ چه کنم؟**
پیام خطا در خط فرمان راینو می‌آید (`ParaMH :: ...`). اکثر خطاها به نسخهٔ گرس‌هاپر مربوط است؛ مطمئن شوید Rhino/Grasshopper به‌روز است و در RHINO 8 از مسیر `RunPythonScript` اجرا کنید. خطای «No module named rhinoscriptutility» مربوط به نسخهٔ ۱٫۰٫۰ بود و از نسخهٔ **۱٫۰٫۱** برطرف شده است؛ پس حتماً آخرین نسخه را دانلود کنید. اگر خطا باقی ماند، متن کامل پیام را همراه با نسخهٔ راینو به‌صورت [Issue](https://github.com/MohammadHasan80/ParaMH/issues) گزارش کنید.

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

**ParaMH** is a free and open-source *parametric maker* plugin for Rhino / Grasshopper. Run the installer once and it builds a complete parametric dashboard on the Grasshopper canvas — a **twisted tower generator** with a panelled facade, floor slabs and vertical mullions, driven by Persian-labelled sliders, plus live height / panel-count readouts. Everything is built **from native Grasshopper components only** (no plugins required) and stays fully editable.

### Installation (3 simple steps)

1. **Download** — Grab `ParaMH_Installer.py` from the [latest release](https://github.com/MohammadHasan80/ParaMH/releases/latest).
2. **Run in Rhino** — Drag & drop the `.py` file onto the Rhino window, or type `RunPythonScript` and pick the file. The script opens Grasshopper, builds the dashboard, saves `ParaMH.gh` into a `ParaMH` folder on your **Desktop** and opens it on the canvas.
3. **Open any time** — Reopen later exactly like the classic workflow: type `Grasshopper` in the Rhino command line → **File > Open Document** → select `ParaMH.gh` → **Open**.

### Requirements

Rhino 6 / 7 / 8 (Windows or macOS). No third-party plugins needed.

### Parameters

| Slider | Range | Default | Effect |
| --- | --- | --- | --- |
| Floors | 4–60 | 18 | Number of levels |
| Floor height | 3.0–4.5 m | 3.4 | Floor-to-floor height |
| Base width | 14–40 m | 22 | First footprint side |
| Base depth | 14–40 m | 22 | Second footprint side |
| Twist (degrees) | −180–180 | 60 | Total twist from base to top |
| Taper | 0–0.8 | 0.25 | Cross-section reduction at roof |
| Panels per floor | 6–40 | 14 | Vertical mullion density |
| Slab thickness | 0.2–1.5 m | 0.5 | Per-floor slab depth |

### Recipe (technical summary)

`Range` → `Multiplication / Negative / Addition` (taper profile) → `Rectangle` (per-floor plan) → `Rotate` (twist) → `Move` (stack) → `Loft` (shell) + `Extrude` (slabs) + `Divide Curve / Shift List / Line` (mullions).

### Notes

- The small sliders named `1`, `-1`, `0`, `pi/180` inside the modeling group are **system constants** — do not touch them.
- If the auto-open step fails on your setup, the manual `File > Open Document` flow always works.
- Please report bugs with your Rhino version via [Issues](https://github.com/MohammadHasan80/ParaMH/issues).

**License:** MIT — see [LICENSE](LICENSE). Inspired by Persian parametric-design tutorials (e.g. the Jahaneon Design Studio install video); all code is original, written from scratch on the native Grasshopper SDK.

</div>
