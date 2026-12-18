# -*- coding: utf-8 -*-
"""
================================================================================
 ParaMH  |  پارامتریک‌ساز  —  Parametric Builder for Rhino & Grasshopper
 Version  : 2.0.0
 License  : MIT
================================================================================

 این اسکریپت «نصب‌کنندهٔ» پلاگین ParaMH است.
 اجرای آن باعث می‌شود یک داشبورد پارامتریک کامل در گرس‌هاپر ساخته شود:
   · ژنراتور دیوار موجی پارامتریک (سبک دکور چوبی لایه‌ای) + سطح Loft
   · اسلایدرهای فارسی (لایه‌ها، عرض/ارتفاع، عمق موج، فاز، برآمدگی و ...)
   · گروه‌بندی و رنگ‌بندی سبز تیره (هم‌سبک داشبورد آموزشی)
   · خروجی تحلیل: تعداد لایه‌ها و بیشترین عمق موج
   · ذخیرهٔ خودکار فایل ParaMH.gh در پوشهٔ ParaMH روی دسکتاپ

 روش اجرا (داخل راینو):
   ۱) دستور RunPythonScript را تایپ کنید و همین فایل را انتخاب کنید، یا
   ۲) فایل را Drag & Drop کنید روی پنجرهٔ راینو.

 سازگار با Rhino 6 / 7 / 8
 بدون وابستگی به rhinoscript / rhinoscriptutility — روی هر دو موتور
 IronPython 2 و Python 3 (RhinoCode) اجرا می‌شود.
================================================================================
"""

import os
import math
import time

# NOTE: عمداً هیچ importی از rhinoscript / rhinoscriptutility / scriptcontext وجود ندارد.
# آن ماژول‌ها فقط در موتور قدیمی IronPython 2 وجود دارند؛ RunPythonScript در Rhino 8
# ممکن است فایل را با موتور Python 3 اجرا کند و در آن صورت خطای
# "No module named rhinoscriptutility" رخ می‌دهد.
# این اسکریپت فقط از RhinoCommon و اسمبلی‌های Grasshopper استفاده می‌کند که
# در هر دو موتور موجود هستند.
import Rhino
import clr

try:
    clr.AddReference("Grasshopper")
except Exception:
    pass

import Grasshopper  # noqa: E402
from Grasshopper.Kernel import GH_Document  # noqa: E402

from System import Environment  # noqa: E402
from System.Drawing import PointF, RectangleF, Color  # noqa: E402

# ------------------------------------------------------------------ constants

VERSION = u"2.0.0"
PLUGIN_TITLE = u"ParaMH — پارامتریک‌ساز"
GH_FILE_NAME = u"ParaMH.gh"

# colour theme (dark green, like the tutorial dashboard)
COL_HEADER_BG = Color.FromArgb(255, 11, 26, 20)      # #0B1A14
COL_HEADER_TX = Color.FromArgb(255, 141, 240, 191)   # #8DF0BF
COL_PANEL_BG = Color.FromArgb(255, 15, 35, 28)       # #0F231C
COL_PANEL_TX = Color.FromArgb(255, 180, 245, 214)    # #B4F5D6
COL_GROUP_BG = Color.FromArgb(255, 17, 43, 34)       # #112B22
COL_GROUP_BR = Color.FromArgb(255, 110, 231, 183)    # #6EE7B7
COL_GROUP_TX = Color.FromArgb(255, 167, 243, 208)    # #A7F3D0
COL_SLIDER = Color.FromArgb(255, 94, 234, 178)       # #5EEAB2

# component registry: key -> (english name candidates, category hints)
REGISTRY = {
    u"ser": ((u"Series",), (u"Sets",)),
    u"range": ((u"Range",), (u"Sets",)),
    u"part": ((u"Partition List",), (u"Sets",)),
    u"mul": ((u"Multiplication",), (u"Math",)),
    u"add": ((u"Addition",), (u"Math",)),
    u"sub": ((u"Subtraction",), (u"Math",)),
    u"div": ((u"Division",), (u"Math",)),
    u"sin": ((u"Sine",), (u"Math",)),
    u"dom": ((u"Construct Domain",), (u"Math",)),
    u"pt": ((u"Construct Point",), (u"Vector",)),
    u"interp": ((u"Interpolate",), (u"Curve",)),
    u"loft": ((u"Loft",), (u"Surface",)),
}

LOG_LINES = []


def log(msg):
    """Print progress to the Rhino command line and keep a local copy."""
    try:
        Rhino.RhinoApp.WriteLine(u"ParaMH :: " + str(msg))
    except Exception:
        pass
    LOG_LINES.append(str(msg))


def message_box(text):
    """Show a message dialog (replacement for rs.MessageBox, works in both engines)."""
    try:
        Rhino.UI.Dialogs.ShowMessage(text, u"ParaMH")
    except Exception:
        try:
            from System.Windows.Forms import MessageBox  # noqa: WPS433
            MessageBox.Show(text, u"ParaMH")
        except Exception:
            Rhino.RhinoApp.WriteLine(text)


# ------------------------------------------------------------- component layer

def get_proxies():
    try:
        return list(Grasshopper.Instances.ComponentServer.ObjectProxies)
    except Exception as ex:
        log(u"! خواندن ComponentServer ممکن نشد: " + str(ex))
        return []


def find_proxy(proxies, names, cats):
    """Find the library object proxy by (english) display name + category hint."""
    best = None
    best_score = -1
    lower_names = [n.lower() for n in names]
    lower_cats = [c.lower() for c in cats]
    for pr in proxies:
        name = u""
        try:
            name = pr.Desc.Name
        except Exception:
            try:
                name = pr.Name
            except Exception:
                continue
        if not name:
            continue
        if name.lower() not in lower_names:
            continue
        score = 1
        try:
            cat = pr.Desc.Category or u""
            sub = pr.Desc.SubCategory or u""
            for c in lower_cats:
                if c in cat.lower() or c in sub.lower():
                    score += 3
        except Exception:
            pass
        if score > best_score:
            best_score = score
            best = pr
    return best


def new_component(kind, proxies):
    """Instantiate a native GH object by name lookup (no hardcoded GUIDs)."""
    names, cats = REGISTRY[kind]
    pr = find_proxy(proxies, names, cats)
    if pr is None:
        raise RuntimeError(u"component not found: " + kind)
    obj = None
    for attr in (u"CreateInstance", u"EmitNewInstance", u"CreateObject"):
        try:
            obj = getattr(pr, attr)()
            if obj is not None:
                break
        except Exception:
            continue
    if obj is None:
        try:
            obj = Grasshopper.Instances.ComponentServer.EmitNewObject(pr.Guid)
        except Exception:
            obj = None
    if obj is None:
        raise RuntimeError(u"cannot instantiate: " + kind)
    return obj


def set_num(obj, prop, val):
    """Set a numeric .NET property; fall back to System.Decimal if needed."""
    try:
        setattr(obj, prop, float(val))
        return True
    except Exception:
        pass
    try:
        from System import Decimal
        setattr(obj, prop, Decimal(str(val)))
        return True
    except Exception:
        pass
    return False


def place(obj, x, y, w=None, h=None):
    """Position an object on the GH canvas (and size it when w/h given)."""
    try:
        if obj.Attributes is None:
            try:
                obj.CreateAttributes()
            except Exception:
                pass
    except Exception:
        pass
    if w is not None:
        try:
            obj.Attributes.Bounds = RectangleF(float(x), float(y), float(w), float(h))
            try:
                obj.Attributes.ExpireLayout()
            except Exception:
                pass
            return
        except Exception:
            pass
    try:
        obj.Attributes.Pivot = PointF(float(x), float(y))
        try:
            obj.Attributes.ExpireLayout()
        except Exception:
            pass
        return
    except Exception:
        pass
    try:
        obj.Attributes.Bounds = RectangleF(float(x), float(y), float(w or 120), float(h or 40))
    except Exception as ex:
        log(u"! چیدمان یک شیء ناموفق بود: " + str(ex))


def out_param(obj, idx=0):
    """Return the output IGH_Param of a component, or the object itself."""
    try:
        ps = obj.Params.Output
        if ps is not None and ps.Count > idx:
            return ps[idx]
    except Exception:
        pass
    return obj


def in_param(obj, names, idx=0):
    """Return a matching input IGH_Param by name, or a positional fallback."""
    lower = [n.lower() for n in names]
    try:
        ins = obj.Params.Input
        if ins is not None:
            for i in range(ins.Count):
                nm = u""
                try:
                    nm = ins[i].Name or u""
                except Exception:
                    pass
                if nm and nm.lower() in lower:
                    return ins[i]
            if ins.Count > idx:
                return ins[idx]
    except Exception:
        pass
    return obj


def connect(doc, src, sp_idx, dst, dst_names, dst_idx=0):
    """Wire src output -> dst input with layered fallbacks."""
    sp = out_param(src, sp_idx)
    tp = in_param(dst, dst_names, dst_idx)
    if sp is None or tp is None or sp is dst:
        log(u"! اتصال ناموفق (پارامتر یافت نشد)")
        return False
    try:
        doc.Connect(sp, tp)
        return True
    except Exception:
        pass
    try:
        tp.AddSource(sp)
        try:
            recips = sp.Recipients
            if recips is not None:
                try:
                    found = False
                    for r in recips:
                        if r is tp:
                            found = True
                            break
                    if not found:
                        recips.Add(tp)
                except Exception:
                    pass
        except Exception:
            pass
        return True
    except Exception as ex:
        log(u"! اتصال سیم ناموفق بود: " + str(ex))
        return False


# ------------------------------------------------------------------ factories

def make_slider(doc, nick, mn, mx, val, decimals=2, integer=False, x=0.0, y=0.0):
    s = Grasshopper.Kernel.Special.GH_NumberSlider()
    try:
        s.NickName = nick
    except Exception:
        pass
    ok_min = set_num(s, u"Minimum", mn)
    ok_max = set_num(s, u"Maximum", mx)
    ok_val = set_num(s, u"Value", val)
    try:
        s.DecimalPlaces = int(decimals)
    except Exception:
        pass
    if integer:
        style = None
        try:
            style = Grasshopper.Kernel.Special.GH_SliderStyle.Integer
        except Exception:
            try:
                style = Grasshopper.Kernel.GH_SliderStyle.Integer
            except Exception:
                style = None
        if style is not None:
            try:
                s.SetSliderStyle(style)
            except Exception:
                try:
                    s.SliderStyle = style
                except Exception:
                    pass
    try:
        if hasattr(s, u"Colour"):
            s.Colour = COL_SLIDER
    except Exception:
        pass
    doc.AddObject(s, False)
    place(s, x, y)
    if not (ok_min and ok_max and ok_val):
        log(u"! تنظیم حدود اسلایدر «" + nick + u"» ناقص بود")
    return s


def make_panel(doc, text, x, y, w=300, h=90, bg=None, tx=None):
    p = Grasshopper.Kernel.Special.GH_Panel()
    try:
        p.UserText = text
    except Exception:
        pass
    try:
        p.NickName = u""
    except Exception:
        pass
    for attr, val in ((u"Colour", bg or COL_PANEL_BG),
                      (u"ColourText", tx or COL_PANEL_TX),
                      (u"TextColour", tx or COL_PANEL_TX)):
        try:
            if hasattr(p, attr):
                setattr(p, attr, val)
        except Exception:
            pass
    doc.AddObject(p, False)
    place(p, x, y, w=w, h=h)
    return p


def make_component(doc, kind, proxies, nick=None, x=0.0, y=0.0):
    comp = new_component(kind, proxies)
    if nick is not None:
        try:
            comp.NickName = nick
        except Exception:
            pass
    doc.AddObject(comp, False)
    place(comp, x, y)
    return comp


def make_group(doc, title, members, pad=22.0):
    """Wrap objects in a visual group. Purely cosmetic — never raises."""
    g = None
    try:
        # GH_Group lives in Grasshopper.Kernel.Special (NOT Grasshopper.Kernel)
        g = Grasshopper.Kernel.Special.GH_Group()
    except Exception:
        try:
            g = Grasshopper.Kernel.GH_Group()
        except Exception:
            g = None
    if g is None:
        log(u"! گروه‌بندی «" + title + u"» پشتیبانی نشد — بدون گروه ادامه می‌دهیم")
        return None
    try:
        g.NickName = title
    except Exception:
        pass
    for m in members:
        added = False
        for meth in (u"AddObject", u"AddMember", u"AddUserObject"):
            try:
                getattr(g, meth)(m)
                added = True
                break
            except Exception:
                continue
        if not added:
            log(u"! عضویت گروهی ناموفق: " + title)
    try:
        doc.AddObject(g, False)
    except Exception:
        try:
            doc.AddGroupObject(g)
        except Exception as ex:
            log(u"! افزودن گروه به سند ناموفق: " + str(ex))
    for attr, val in ((u"Colour", COL_GROUP_BG),
                      (u"ColourBorder", COL_GROUP_BR),
                      (u"BorderColour", COL_GROUP_BR),
                      (u"TextColour", COL_GROUP_TX)):
        try:
            if hasattr(g, attr):
                setattr(g, attr, val)
        except Exception:
            pass
    try:
        xs = []
        ys = []
        for m in members:
            try:
                b = m.Attributes.Bounds
                xs.extend([b.Left, b.Right])
                ys.extend([b.Top, b.Bottom])
            except Exception:
                pass
        if xs:
            from Rhino.Geometry import Rectangle3d, Plane, Point3d
            x0 = min(xs) - pad
            y0 = min(ys) - pad
            x1 = max(xs) + pad
            y1 = max(ys) + pad
            try:
                g.Box = Rectangle3d(Plane.WorldXY,
                                    Point3d(x0, y0, 0),
                                    Point3d(x1, y1, 0))
            except Exception:
                pass
    except Exception:
        pass
    return g


# --------------------------------------------------------------- layout table

COL_W = 185.0
ROW_H = 82.0
LOGIC_X = 440.0
LOGIC_Y = 310.0


def cell(col, row):
    return (LOGIC_X + col * COL_W, LOGIC_Y + row * ROW_H)


# ------------------------------------------------------------------ main build

def build_document():
    doc = GH_Document()
    try:
        doc.Name = u"ParaMH"
    except Exception:
        pass
    proxies = get_proxies()
    if not proxies:
        raise RuntimeError(u"Grasshopper object library is empty")

    # ---------- 1) header + instruction panels -----------------------------
    header = make_panel(
        doc,
        u"▌▌  پارامتریک‌ساز ParaMH  —  نسخه ۲٫۰٫۰\n"
        u"ژنراتور دیوار موجی پارامتریک (سبک دکور چوبی لایه‌ای) برای راینو و گرس‌هاپر\n"
        u"سازگار با Rhino 6 / 7 / 8   ·   متن‌باز تحت لایسنس MIT",
        40, 20, w=580, h=78, bg=COL_HEADER_BG, tx=COL_HEADER_TX)

    guide = make_panel(
        doc,
        u"راهنمای سریع:\n"
        u"۱) اسلایدرهای گروه «ورودی و تنظیمات» را حرکت دهید؛ دیوار موجی به‌صورت زنده به‌روز می‌شود.\n"
        u"۲) خروجی اصلی: سطح موجی (Loft) از لایه‌های افقی — شبیه دکور چوبی پارامتریک.\n"
        u"۳) «جابجایی فاز لایه‌ها» جریان موج را مورب می‌کند؛ «برآمدگی میانی» برجستگی وسط پنل را تنظیم می‌کند.\n"
        u"نکته: اسلایدرهای کوچک گروه «موتور ریاضی موج» ثابت‌های سیستمی‌اند؛ تغییرشان ندهید.\n"
        u"ذخیره: File > Save Document   |   حذف پلاگین: کافی است فایل را باز نکنید.",
        40, 108, w=580, h=158)

    # ---------- 2) input sliders -------------------------------------------
    sl_n = make_slider(doc, u"تعداد لایه‌ها", 8, 80, 40, integer=True,
                       x=60, y=310)
    sl_h = make_slider(doc, u"ارتفاع پنل (متر)", 0.4, 2.5, 1.8,
                       decimals=2, x=60, y=384)
    sl_w = make_slider(doc, u"عرض پنل (متر)", 0.4, 3.0, 1.2,
                       decimals=2, x=60, y=458)
    sl_a = make_slider(doc, u"عمق موج (متر)", 0.01, 0.45, 0.16,
                       decimals=2, x=60, y=532)
    sl_f = make_slider(doc, u"تعداد موج‌ها", 1, 12, 5, integer=True,
                       x=60, y=606)
    sl_s = make_slider(doc, u"جابجایی فاز لایه‌ها", -1.5, 1.5, 0.45,
                       decimals=2, x=60, y=680)
    sl_m = make_slider(doc, u"نقاط هر لایه", 12, 120, 60, integer=True,
                       x=60, y=754)
    sl_b = make_slider(doc, u"برآمدگی میانی", 0.0, 1.0, 1.0,
                       decimals=2, x=60, y=828)

    # ---------- 3) wave math engine -----------------------------------------
    ser = make_component(doc, u"ser", proxies, x=cell(0, 0)[0], y=cell(0, 0)[1])
    part = make_component(doc, u"part", proxies, x=cell(1, 0)[0], y=cell(1, 0)[1])
    mul_z = make_component(doc, u"mul", proxies, x=cell(2, 0)[0], y=cell(2, 0)[1])
    div_t = make_component(doc, u"div", proxies, x=cell(3, 0)[0], y=cell(3, 0)[1])
    mul_tp = make_component(doc, u"mul", proxies, x=cell(4, 0)[0], y=cell(4, 0)[1])
    sin_env = make_component(doc, u"sin", proxies, x=cell(5, 0)[0], y=cell(5, 0)[1])
    mul_b1 = make_component(doc, u"mul", proxies, x=cell(6, 0)[0], y=cell(6, 0)[1])
    env = make_component(doc, u"add", proxies, x=cell(7, 0)[0], y=cell(7, 0)[1])

    sub1 = make_component(doc, u"sub", proxies, x=cell(0, 1)[0], y=cell(0, 1)[1])
    div_gap = make_component(doc, u"div", proxies, x=cell(1, 1)[0], y=cell(1, 1)[1])
    mul_phase = make_component(doc, u"mul", proxies, x=cell(2, 1)[0], y=cell(2, 1)[1])
    sub_b = make_component(doc, u"sub", proxies, x=cell(3, 1)[0], y=cell(3, 1)[1])
    dom = make_component(doc, u"dom", proxies, x=cell(4, 1)[0], y=cell(4, 1)[1])
    rng = make_component(doc, u"range", proxies, x=cell(5, 1)[0], y=cell(5, 1)[1])
    mul_2fpi = make_component(doc, u"mul", proxies, x=cell(6, 1)[0], y=cell(6, 1)[1])
    div_kw = make_component(doc, u"div", proxies, x=cell(7, 1)[0], y=cell(7, 1)[1])
    mul_xk = make_component(doc, u"mul", proxies, x=cell(8, 1)[0], y=cell(8, 1)[1])

    arg = make_component(doc, u"add", proxies, x=cell(8, 2)[0], y=cell(8, 2)[1])
    sin_y = make_component(doc, u"sin", proxies, x=cell(9, 2)[0], y=cell(9, 2)[1])
    mul_y1 = make_component(doc, u"mul", proxies, x=cell(9, 3)[0], y=cell(9, 3)[1])
    mul_y2 = make_component(doc, u"mul", proxies, x=cell(9, 4)[0], y=cell(9, 4)[1])

    # hidden system constants
    c_1 = make_slider(doc, u"1", 1, 1, 1, decimals=0,
                      x=cell(0, 2)[0], y=cell(0, 2)[1])
    c_pi = make_slider(doc, u"pi", 0.0, 10.0, 3.14159, decimals=5,
                       x=cell(4, 2)[0], y=cell(4, 2)[1])
    c_2pi = make_slider(doc, u"2pi", 0.0, 10.0, 6.28318, decimals=5,
                        x=cell(6, 2)[0], y=cell(6, 2)[1])

    # ---------- 4) geometry --------------------------------------------------
    pt = make_component(doc, u"pt", proxies, x=cell(8, 4)[0], y=cell(8, 4)[1])
    crv = make_component(doc, u"interp", proxies, x=cell(8, 5)[0], y=cell(8, 5)[1])
    loft = make_component(doc, u"loft", proxies, x=cell(9, 5)[0], y=cell(9, 5)[1])

    # ---------- 5) wires -----------------------------------------------------
    connect(doc, sl_n, 0, sub1, (u"a", u"x"), 0)
    connect(doc, c_1, 0, sub1, (u"b", u"y"), 1)
    connect(doc, sl_h, 0, div_gap, (u"a", u"x"), 0)
    connect(doc, sub1, 0, div_gap, (u"b", u"y"), 1)

    connect(doc, sl_n, 0, ser, (u"count", u"c", u"n"), 2)
    connect(doc, ser, 0, part, (u"list", u"l", u"data"), 0)
    connect(doc, c_1, 0, part, (u"size", u"s", u"n"), 1)

    connect(doc, part, 0, div_t, (u"a", u"x"), 0)
    connect(doc, sub1, 0, div_t, (u"b", u"y"), 1)
    connect(doc, div_t, 0, mul_tp, (u"a", u"x"), 0)
    connect(doc, c_pi, 0, mul_tp, (u"b", u"y"), 1)
    connect(doc, mul_tp, 0, sin_env, (u"angle", u"value", u"x", u"a"), 0)
    connect(doc, sin_env, 0, mul_b1, (u"a", u"x"), 0)
    connect(doc, sl_b, 0, mul_b1, (u"b", u"y"), 1)
    connect(doc, c_1, 0, sub_b, (u"a", u"x"), 0)
    connect(doc, sl_b, 0, sub_b, (u"b", u"y"), 1)
    connect(doc, sub_b, 0, env, (u"a", u"x"), 0)
    connect(doc, mul_b1, 0, env, (u"b", u"y"), 1)

    connect(doc, part, 0, mul_phase, (u"a", u"x"), 0)
    connect(doc, sl_s, 0, mul_phase, (u"b", u"y"), 1)
    connect(doc, part, 0, mul_z, (u"a", u"x"), 0)
    connect(doc, div_gap, 0, mul_z, (u"b", u"y"), 1)

    connect(doc, sl_w, 0, dom, (u"end", u"e", u"b", u"y"), 1)
    connect(doc, dom, 0, rng, (u"domain", u"d"), 0)
    connect(doc, sl_m, 0, rng, (u"steps", u"s", u"count", u"n"), 1)

    connect(doc, sl_f, 0, mul_2fpi, (u"a", u"x"), 0)
    connect(doc, c_2pi, 0, mul_2fpi, (u"b", u"y"), 1)
    connect(doc, mul_2fpi, 0, div_kw, (u"a", u"x"), 0)
    connect(doc, sl_w, 0, div_kw, (u"b", u"y"), 1)
    connect(doc, rng, 0, mul_xk, (u"a", u"x"), 0)
    connect(doc, div_kw, 0, mul_xk, (u"b", u"y"), 1)
    connect(doc, mul_xk, 0, arg, (u"a", u"x"), 0)
    connect(doc, mul_phase, 0, arg, (u"b", u"y"), 1)
    connect(doc, arg, 0, sin_y, (u"angle", u"value", u"x", u"a"), 0)
    connect(doc, sin_y, 0, mul_y1, (u"a", u"x"), 0)
    connect(doc, env, 0, mul_y1, (u"b", u"y"), 1)
    connect(doc, mul_y1, 0, mul_y2, (u"a", u"x"), 0)
    connect(doc, sl_a, 0, mul_y2, (u"b", u"y"), 1)

    connect(doc, rng, 0, pt, (u"x",), 0)
    connect(doc, mul_y2, 0, pt, (u"y",), 1)
    connect(doc, mul_z, 0, pt, (u"z",), 2)
    connect(doc, pt, 0, crv, (u"points", u"p", u"vertices", u"v"), 0)
    connect(doc, crv, 0, loft, (u"curves", u"c", u"sections", u"profiles"), 0)

    # ---------- 6) analysis outputs -----------------------------------------
    pnl_layers = make_panel(doc, u"تعداد لایه‌های دیوار ←",
                            cell(1, 8)[0], cell(1, 8)[1], w=240, h=54)
    pnl_depth = make_panel(doc, u"بیشترین عمق موج (متر) ←",
                           cell(1, 9)[0], cell(1, 9)[1], w=240, h=54)
    connect(doc, sl_n, 0, pnl_layers, (u"value", u"in", u"v", u"data"), 0)
    connect(doc, sl_a, 0, pnl_depth, (u"value", u"in", u"v", u"data"), 0)

    # ---------- 7) groups -----------------------------------------------------
    make_group(doc, u"🎛  ورودی و تنظیمات",
               [sl_n, sl_h, sl_w, sl_a, sl_f, sl_s, sl_m, sl_b])
    make_group(doc, u"⚙  موتور ریاضی موج",
               [ser, part, mul_z, div_t, mul_tp, sin_env, mul_b1, env,
                sub1, div_gap, mul_phase, sub_b, dom, rng,
                mul_2fpi, div_kw, mul_xk, arg, sin_y, mul_y1, mul_y2,
                c_1, c_pi, c_2pi])
    make_group(doc, u"🧱  هندسه و خروجی", [pt, crv, loft])
    make_group(doc, u"📊  نمودار و تحلیل", [pnl_layers, pnl_depth])

    # ---------- 8) solve -------------------------------------------------------
    solved = False
    try:
        doc.NewSolution(True)
        solved = True
    except Exception:
        try:
            doc.NewSolution()
            solved = True
        except Exception as ex:
            log(u"! حل اولیه ناموفق: " + str(ex))
    log(u"ساخت سند: " + (u"موفق ✅" if solved else u"بدون حل اولیه"))
    return doc, [header, guide]


def pick_output_folder():
    desk = u""
    try:
        desk = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory)
    except Exception:
        desk = u""
    candidates = []
    if desk:
        candidates.append(desk)
    try:
        candidates.append(os.path.expanduser(u"~"))
    except Exception:
        pass
    for base in candidates:
        if base and os.path.isdir(base):
            folder = os.path.join(base, u"ParaMH")
            try:
                if not os.path.isdir(folder):
                    os.makedirs(folder)
                return folder
            except Exception:
                continue
    return None


def save_document(doc, folder):
    if folder is None:
        return None, False
    path = os.path.join(folder, GH_FILE_NAME)
    try:
        if os.path.isfile(path):
            try:
                os.remove(path)
            except Exception:
                pass
    except Exception:
        pass
    saved = False
    # primary: GH_DocumentIO.SaveQuiet(path)  (verified API)
    try:
        io = Grasshopper.Kernel.GH_DocumentIO(doc)
        io.SaveQuiet(path)
        saved = os.path.isfile(path)
    except Exception as ex:
        log(u"! SaveQuiet ناموفق: " + str(ex))
    if not saved:
        try:
            doc.FilePath = path
            io = Grasshopper.Kernel.GH_DocumentIO(doc)
            io.Save()
            saved = os.path.isfile(path)
        except Exception as ex:
            log(u"! Save ناموفق: " + str(ex))
    if saved:
        log(u"فایل ذخیره شد: " + path)
    return path, saved


def open_in_grasshopper(doc, path):
    """Try to show the dashboard on the GH canvas. Returns True on success."""
    # never clobber a definition the user already has open
    try:
        current = Grasshopper.Instances.ActiveCanvas.Document
        if current is not None and current.ObjectCount > 0:
            log(u"بوم گرس‌هاپر دارای تعریف فعال است؛ بازکردن خودکار انجام نشد")
            return False
    except Exception:
        pass

    gh_plugin = None
    try:
        gh_plugin = Rhino.RhinoApp.GetPlugInObject(u"Grasshopper")
    except Exception:
        gh_plugin = None

    if gh_plugin is not None and path is not None:
        for candidate in (path, chr(34) + path + chr(34)):
            try:
                ok = gh_plugin.OpenDocument(candidate)
                if ok is None or bool(ok):
                    try:
                        gh_plugin.ShowEditor()
                    except Exception:
                        pass
                    return True
            except Exception:
                continue

    # fallback 1: the _GrassHopperOpen command
    if path is not None:
        try:
            if Rhino.RhinoApp.RunScript(u"_GrassHopperOpen \"" + path + u"\"", False):
                return True
        except Exception:
            pass

    # fallback 2: document editor
    try:
        Rhino.RhinoApp.RunScript(u"_Grasshopper", False)
    except Exception:
        pass
    editor = None
    for _ in range(12):
        try:
            editor = Grasshopper.Instances.DocumentEditor
        except Exception:
            editor = None
        if editor is not None:
            break
        time.sleep(0.2)
    if editor is not None:
        if path is not None:
            try:
                editor.OpenDocument(path)
                return True
            except Exception:
                pass
        try:
            editor.OpenDocument(doc)
            return True
        except Exception:
            pass

    # fallback 3: assign to the active canvas
    try:
        Grasshopper.Instances.ActiveCanvas.Document = doc
        return True
    except Exception:
        return False


def main():
    log(u"نصب ParaMH نسخه " + VERSION + u" آغاز شد ...")
    doc, _panels = build_document()
    folder = pick_output_folder()
    path, saved = save_document(doc, folder)
    opened = open_in_grasshopper(doc, path)

    try:
        doc.NewSolution()
    except Exception:
        pass

    if saved:
        open_msg = (u"داشبورد روی بوم گرس‌هاپر باز شد ✅"
                    if opened else
                    u"باز شدن خودکار انجام نشد — طبق مراحل زیر باز کنید")
        msg = (u"✅ نصب ParaMH کامل شد!\n\n"
               + u"فایل پلاگین:\n" + (path or u"?") + u"\n\n"
               + open_msg + u"\n\n"
               + u"مراحل بعدی:\n"
               + u"۱) اگر پنجره گرس‌هاپر باز نیست: دستور Grasshopper را اجرا کنید.\n"
               + u"۲) File > Open Document → انتخاب فایل ParaMH.gh\n"
               + u"۳) اسلایدرهای «ورودی و تنظیمات» را حرکت دهید و لذت ببرید!")
        try:
            message_box(msg)
        except Exception:
            pass
    else:
        try:
            message_box(u"پلاگین ساخته شد اما ذخیرهٔ فایل ناموفق بود.\n"
                          u"در گرس‌هاپر از منوی File > Save Document استفاده کنید.")
        except Exception:
            pass


try:
    main()
except Exception as ex:
    try:
        Rhino.RhinoApp.WriteLine(u"ParaMH ERROR :: " + str(ex))
    except Exception:
        pass
    try:
        message_box(u"خطا در اجرای نصب‌کنندهٔ ParaMH:\n"
                      + str(ex)
                      + u"\n\nلطفاً این خطا را به‌صورت Issue در مخزن گیت‌هاب گزارش دهید.")
    except Exception:
        pass
