# -*- coding: utf-8 -*-
"""
================================================================================
 ParaMH  |  پارامتریک‌ساز  —  Parametric Builder for Rhino & Grasshopper
 Version  : 1.0.2
 License  : MIT
================================================================================

 این اسکریپت «نصب‌کنندهٔ» پلاگین ParaMH است.
 اجرای آن باعث می‌شود یک داشبورد پارامتریک کامل در گرس‌هاپر ساخته شود:
   · ژنراتور برج پیچشی + نمای پنلی + دال طبقات
   · اسلایدرهای فارسی (تعداد طبقات، پیچش، باریک‌شدگی، پنل‌ها و ...)
   · گروه‌بندی و رنگ‌بندی سبز تیره (هم‌سبک داشبورد آموزشی)
   · خروجی تحلیل: ارتفاع کل برج و تعداد کل پنل‌ها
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

VERSION = u"1.0.2"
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
    u"sub": ((u"Subtraction",), (u"Math",)),
    u"range": ((u"Range",), (u"Sets",)),
    u"mul": ((u"Multiplication",), (u"Math",)),
    u"neg": ((u"Negative",), (u"Math",)),
    u"add": ((u"Addition",), (u"Math",)),
    u"rect": ((u"Rectangle",), (u"Curve",)),
    u"rot": ((u"Rotate",), (u"Transform",)),
    u"mov": ((u"Move",), (u"Transform",)),
    u"ser": ((u"Series",), (u"Sets",)),
    u"unitz": ((u"Unit Z",), (u"Vector",)),
    u"loft": ((u"Loft",), (u"Surface",)),
    u"ext": ((u"Extrude",), (u"Surface",)),
    u"div": ((u"Divide Curve",), (u"Curve",)),
    u"shl": ((u"Shift List",), (u"Sets",)),
    u"lin": ((u"Line",), (u"Vector", u"Curve")),
    u"cul": ((u"Cull Index",), (u"Sets",)),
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
        u"▌▌  پارامتریک‌ساز ParaMH  —  نسخه ۱٫۰٫۲\n"
        u"ژنراتور پارامتریک برج پیچشی + نمای پنلی برای راینو و گرس‌هاپر\n"
        u"سازگار با Rhino 6 / 7 / 8   ·   متن‌باز تحت لایسنس MIT",
        40, 20, w=580, h=78, bg=COL_HEADER_BG, tx=COL_HEADER_TX)

    guide = make_panel(
        doc,
        u"راهنمای سریع:\n"
        u"۱) اسلایدرهای گروه «ورودی و تنظیمات» را حرکت دهید؛ برج به‌صورت زنده به‌روز می‌شود.\n"
        u"۲) خروجی‌ها در راینو: پوسته برج (Loft) + دال طبقات (Extrude) + قوطی‌های نما.\n"
        u"۳) ارتفاع کل و تعداد پنل‌ها در گروه «نمودار و تحلیل» دیده می‌شود.\n"
        u"نکته: اسلایدرهای کوچک گروه «هندسه و مدل‌سازی» ثابت‌های سیستمی‌اند؛ تغییرشان ندهید.\n"
        u"ذخیره: File > Save Document   |   حذف پلاگین: کافی است فایل را نباز کنید.",
        40, 108, w=580, h=140)

    # ---------- 2) input sliders -------------------------------------------
    sl_floors = make_slider(doc, u"تعداد طبقات", 4, 60, 18, integer=True,
                            x=60, y=310)
    sl_floor_h = make_slider(doc, u"ارتفاع هر طبقه", 3.0, 4.5, 3.4,
                             decimals=2, x=60, y=384)
    sl_w = make_slider(doc, u"عرض پایه (متر)", 14, 40, 22, decimals=1,
                       x=60, y=458)
    sl_d = make_slider(doc, u"عمق پایه (متر)", 14, 40, 22, decimals=1,
                       x=60, y=532)
    sl_twist = make_slider(doc, u"میزان پیچش (درجه)", -180, 180, 60,
                           decimals=0, x=60, y=606)
    sl_taper = make_slider(doc, u"میزان باریک‌شدگی", 0.0, 0.8, 0.25,
                           decimals=2, x=60, y=680)
    sl_panels = make_slider(doc, u"تعداد پنل هر طبقه", 6, 40, 14,
                            integer=True, x=60, y=754)
    sl_slab = make_slider(doc, u"ضخامت دال (متر)", 0.2, 1.5, 0.5,
                          decimals=2, x=60, y=828)

    # ---------- 3) parametric logic -----------------------------------------
    sub = make_component(doc, u"sub", proxies, x=cell(0, 0)[0], y=cell(0, 0)[1])
    rng = make_component(doc, u"range", proxies, x=cell(1, 0)[0], y=cell(1, 0)[1])
    mul_t = make_component(doc, u"mul", proxies, x=cell(2, 0)[0], y=cell(2, 0)[1])
    neg = make_component(doc, u"neg", proxies, x=cell(3, 0)[0], y=cell(3, 0)[1])
    add_s = make_component(doc, u"add", proxies, x=cell(4, 0)[0], y=cell(4, 0)[1])
    mul_w = make_component(doc, u"mul", proxies, x=cell(5, 0)[0], y=cell(5, 0)[1])
    mul_d = make_component(doc, u"mul", proxies, x=cell(5, 1)[0], y=cell(5, 1)[1])
    rect = make_component(doc, u"rect", proxies, x=cell(6, 0)[0], y=cell(6, 0)[1])

    mul_deg = make_component(doc, u"mul", proxies, x=cell(2, 3)[0], y=cell(2, 3)[1])
    rot = make_component(doc, u"rot", proxies, x=cell(6, 3)[0], y=cell(6, 3)[1])
    ser = make_component(doc, u"ser", proxies, x=cell(4, 4)[0], y=cell(4, 4)[1])
    vz1 = make_component(doc, u"unitz", proxies, x=cell(5, 4)[0], y=cell(5, 4)[1])
    mov = make_component(doc, u"mov", proxies, x=cell(7, 3)[0], y=cell(7, 3)[1])
    loft = make_component(doc, u"loft", proxies, x=cell(8, 3)[0], y=cell(8, 3)[1])
    vz2 = make_component(doc, u"unitz", proxies, x=cell(7, 5)[0], y=cell(7, 5)[1])
    ext = make_component(doc, u"ext", proxies, x=cell(8, 5)[0], y=cell(8, 5)[1])
    div = make_component(doc, u"div", proxies, x=cell(6, 6)[0], y=cell(6, 6)[1])
    shl = make_component(doc, u"shl", proxies, x=cell(7, 6)[0], y=cell(7, 6)[1])
    lin = make_component(doc, u"lin", proxies, x=cell(8, 6)[0], y=cell(8, 6)[1])
    cul = make_component(doc, u"cul", proxies, x=cell(9, 6)[0], y=cell(9, 6)[1])

    # hidden system constants
    c1 = make_slider(doc, u"1", 1, 1, 1, decimals=0,
                     x=cell(0, 2)[0], y=cell(0, 2)[1])
    c_m1 = make_slider(doc, u"-1", -1, -1, -1, decimals=0,
                       x=cell(7, 7)[0], y=cell(7, 7)[1])
    c_0 = make_slider(doc, u"0", 0, 0, 0, decimals=0,
                      x=cell(9, 7)[0], y=cell(9, 7)[1])

    # rotate works with radians; try the degrees toggle first
    degrees_mode = False
    for attr in (u"InDegrees", u"UseDegrees", u"Degrees"):
        try:
            if hasattr(rot, attr):
                setattr(rot, attr, True)
                degrees_mode = True
                break
        except Exception:
            continue
    mul_rad = None
    if not degrees_mode:
        mul_rad = make_component(doc, u"mul", proxies,
                                 x=cell(3, 3)[0], y=cell(3, 3)[1])
        c_pi = make_slider(doc, u"pi/180", 0.0, 1.0,
                           math.pi / 180.0, decimals=9,
                           x=cell(3, 4)[0], y=cell(3, 4)[1])
        connect(doc, c_pi, 0, mul_rad, (u"b", u"y"), 1)

    # ---------- 4) wires -----------------------------------------------------
    connect(doc, sl_floors, 0, sub, (u"a", u"x", u"input"), 0)
    connect(doc, c1, 0, sub, (u"b", u"y"), 1)
    connect(doc, sub, 0, rng, (u"steps", u"n", u"s"), 1)

    connect(doc, sl_taper, 0, mul_t, (u"a", u"x"), 0)
    connect(doc, rng, 0, mul_t, (u"b", u"y"), 1)
    connect(doc, mul_t, 0, neg, (u"a", u"x", u"input"), 0)
    connect(doc, neg, 0, add_s, (u"a", u"x"), 0)
    connect(doc, c1, 0, add_s, (u"b", u"y"), 1)

    connect(doc, sl_w, 0, mul_w, (u"a", u"x"), 0)
    connect(doc, add_s, 0, mul_w, (u"b", u"y"), 1)
    connect(doc, sl_d, 0, mul_d, (u"a", u"x"), 0)
    connect(doc, add_s, 0, mul_d, (u"b", u"y"), 1)
    connect(doc, mul_w, 0, rect, (u"w", u"width"), 1)
    connect(doc, mul_d, 0, rect, (u"h", u"height", u"d"), 2)

    connect(doc, sl_twist, 0, mul_deg, (u"a", u"x"), 0)
    connect(doc, rng, 0, mul_deg, (u"b", u"y"), 1)
    if degrees_mode:
        connect(doc, mul_deg, 0, rot, (u"angle", u"a"), 1)
    else:
        connect(doc, mul_deg, 0, mul_rad, (u"a", u"x"), 0)
        connect(doc, mul_rad, 0, rot, (u"angle", u"a"), 1)
    connect(doc, rect, 0, rot, (u"geometry", u"g", u"curve", u"object"), 0)

    connect(doc, sl_floor_h, 0, ser, (u"step", u"n"), 1)
    connect(doc, sl_floors, 0, ser, (u"count", u"c"), 2)
    connect(doc, ser, 0, vz1, (u"unit", u"factor", u"amplitude", u"s", u"f"), 0)
    connect(doc, rot, 0, mov, (u"geometry", u"g", u"curve", u"object"), 0)
    connect(doc, vz1, 0, mov, (u"motion", u"m", u"vector", u"v"), 1)

    connect(doc, mov, 0, loft, (u"curves", u"c", u"curve", u"edges", u"e"), 0)

    connect(doc, sl_slab, 0, vz2, (u"unit", u"factor", u"amplitude", u"s", u"f"), 0)
    connect(doc, mov, 0, ext, (u"surface", u"s", u"curve", u"geometry", u"shape"), 0)
    connect(doc, vz2, 0, ext, (u"direction", u"d", u"vector", u"dist"), 1)

    connect(doc, mov, 0, div, (u"curve", u"c", u"geometry"), 0)
    connect(doc, sl_panels, 0, div, (u"count", u"n", u"k"), 1)
    connect(doc, div, 0, shl, (u"list", u"l"), 0)
    connect(doc, c_m1, 0, shl, (u"shift", u"s"), 1)
    connect(doc, div, 0, lin, (u"a", u"x"), 0)
    connect(doc, shl, 0, lin, (u"b", u"y"), 1)
    connect(doc, lin, 0, cul, (u"list", u"l"), 0)
    connect(doc, c_0, 0, cul, (u"index", u"i"), 1)

    # ---------- 5) analysis outputs -----------------------------------------
    hgt = make_component(doc, u"mul", proxies, x=cell(0, 8)[0], y=cell(0, 8)[1])
    cnt = make_component(doc, u"mul", proxies, x=cell(0, 9)[0], y=cell(0, 9)[1])
    pnl_h = make_panel(doc, u"ارتفاع کل برج (متر) ←",
                       cell(1, 8)[0], cell(1, 8)[1], w=240, h=54)
    pnl_cnt = make_panel(doc, u"تعداد کل پنل‌های نما ←",
                         cell(1, 9)[0], cell(1, 9)[1], w=240, h=54)
    connect(doc, sl_floors, 0, hgt, (u"a", u"x"), 0)
    connect(doc, sl_floor_h, 0, hgt, (u"b", u"y"), 1)
    connect(doc, hgt, 0, pnl_h, (u"value", u"in", u"v", u"data"), 0)
    connect(doc, sl_floors, 0, cnt, (u"a", u"x"), 0)
    connect(doc, sl_panels, 0, cnt, (u"b", u"y"), 1)
    connect(doc, cnt, 0, pnl_cnt, (u"value", u"in", u"v", u"data"), 0)

    # ---------- 6) groups -----------------------------------------------------
    make_group(doc, u"🎛  ورودی و تنظیمات",
               [sl_floors, sl_floor_h, sl_w, sl_d, sl_twist,
                sl_taper, sl_panels, sl_slab])
    logic_members = [sub, rng, mul_t, neg, add_s, mul_w, mul_d, rect,
                     mul_deg, rot, ser, vz1, mov, loft, vz2, ext,
                     div, shl, lin, cul, c1, c_m1, c_0]
    if mul_rad is not None:
        logic_members.append(mul_rad)
    make_group(doc, u"⚙  هندسه و مدل‌سازی", logic_members)
    make_group(doc, u"📊  نمودار و تحلیل", [hgt, cnt, pnl_h, pnl_cnt])

    # ---------- 7) solve -------------------------------------------------------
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
