# ParaMH — Changelog

## v1.0.2 — 2026-12-19

رفع خطای «GH_Group» در هنگام ساخت داشبورد / Fixed the GH_Group crash during dashboard build.

### رفع شد / Fixed

- اجرای نصب‌کننده دیگر با خطای
  «'Grasshopper.Kernel' object has no attribute 'GH_Group'» متوقف نمی‌شود.
  (The installer no longer stops with "'Grasshopper.Kernel' object has no
  attribute 'GH_Group'".)
- علت: کلاس `GH_Group` در فضای‌نام `Grasshopper.Kernel.Special` قرار دارد،
  نه در `Grasshopper.Kernel`؛ سازندهٔ گروه اکنون با نام‌فضای صحیح و با جایگزین
  احتیاطی فراخوانی می‌شود.
  (Root cause: the `GH_Group` class lives in `Grasshopper.Kernel.Special`, not
  `Grasshopper.Kernel`; the group constructor now uses the correct namespace
  with a cautious fallback.)
- گروه‌بندی حالا «اختیاری و امن» است: اگر در نسخه‌ای از گرس‌هاپر ساخت گروه
  ممکن نباشد، نصب بدون گروه ادامه می‌یابد و هیچ خطایی رخ نمی‌دهد.
  (Grouping is now optional and safe: if group creation is unavailable, the
  install continues without groups and never aborts.)

## v1.0.1 — 2026-12-19

رفع مشکل اجرا در Rhino 8 / RunPythonScript compatibility fix.

### رفع شد / Fixed

- اجرای نصب‌کننده از مسیر `RunPythonScript` در Rhino 8 دیگر با خطای
  «No module named rhinoscriptutility» مواجه نمی‌شود.
  (Running the installer via `RunPythonScript` in Rhino 8 no longer fails with
  "No module named rhinoscriptutility".)
- علت: ماژول `rhinoscriptutility` فقط در موتور قدیمی IronPython 2 وجود دارد؛
  Rhino 8 ممکن است فایل را با موتور Python 3 (RhinoCode) اجرا کند.
  (Root cause: `rhinoscriptutility` only exists in the legacy IronPython 2
  engine, while Rhino 8 may execute the file under the Python 3 engine.)
- وابستگی‌های rhinoscript حذف شدند: `rs.Command` → `RhinoApp.RunScript` و
  `rs.MessageBox` → `Rhino.UI.Dialogs.ShowMessage` (با سازوکار جایگزین).
  اسکریپت اکنون فقط از RhinoCommon و اجزای بومی گرس‌هاپر استفاده می‌کند و روی
  هر دو موتور IronPython 2 و Python 3 اجرا می‌شود.
  (All rhinoscript dependencies were removed; the script now relies on
  RhinoCommon only and runs on both the IronPython 2 and Python 3 engines.)

## v1.0.0 — 2025-12-18

اولین نسخهٔ عمومی / First public release.

### اضافه شد / Added

- نصب‌کنندهٔ تک‌فایلی `ParaMH_Installer.py` سازگار با Rhino 6 / 7 / 8
  (Single-file installer compatible with Rhino 6 / 7 / 8).
- ژنراتور برج پیچشی: پوستهٔ Loft + دال طبقات + قوطی‌های عمودی نما
  (Twisted tower generator: Loft shell + floor slabs + vertical facade mullions).
- ۸ اسلایدر پارامتریک با برچسب فارسی + ثابت‌های سیستمی پنهان
  (8 Persian-labelled parametric sliders + hidden system constants).
- داشبورد سبز تیره: پنل عنوان، پنل راهنما، سه گروه رنگی
  (Dark-green dashboard: header, quick guide, three colored groups).
- شاخص‌های تحلیل زنده: ارتفاع کل برج و تعداد کل پنل‌ها
  (Live analysis readouts: total height and total panel count).
- ذخیرهٔ خودکار `ParaMH.gh` روی دسکتاپ و باز شدن خودکار روی بوم گرس‌هاپر
  (Auto-save to Desktop and auto-open on the GH canvas, with layered fallbacks).
- README دوزبانه + راهنمای نصب تفصیلی فارسی/انگلیسی
  (Bilingual README + detailed Persian/English install guides).
