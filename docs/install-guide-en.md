# ParaMH — Full Installation & Activation Guide (English)

> This is the detailed guide. For the quick overview see the [README](../README.md).

## Contents

1. [Requirements](#req)
2. [Download the plugin](#download)
3. [Run the installer inside Rhino](#run)
4. [Open the file in Grasshopper — 3 steps](#three-steps)
5. [Using the dashboard](#usage)
6. [Saving, copying and sharing](#saving)
7. [Troubleshooting](#trouble)
8. [Uninstalling](#uninstall)

---

## <a name="req"></a>1) Requirements

| Item | Details |
| --- | --- |
| Software | Rhinoceros **6**, **7** or **8** |
| Platform | Windows or macOS |
| Third-party plugins | **None** — ParaMH uses only native Grasshopper components |
| Internet | Only to download the plugin itself |

## <a name="download"></a>2) Download the plugin

1. Go to the releases page:
   `https://github.com/MohammadHasan80/ParaMH/releases/latest`
2. Under **Assets**, download either:
   - `ParaMH_Installer.py` (~30 KB) — that is all you need; or
   - the full `ParaMH_v1.0.2.zip` bundle and extract it.

## <a name="run"></a>3) Run the installer inside Rhino

**Method A — Drag & Drop (recommended):**
Drag `ParaMH_Installer.py` from your downloads folder onto the Rhino window.

**Method B — Command line:**
Type in the Rhino command line:

```text
RunPythonScript
```

Then select `ParaMH_Installer.py` in the file dialog and click **Open**.

### What happens?

The script performs the following steps, logging each one to the Rhino command line (`ParaMH :: ...`):

1. Scans the Grasshopper object library;
2. Builds the dashboard: header panel + quick-guide panel + 8 Persian sliders + the full parametric geometry chain + analysis panels;
3. Groups and colors everything (dark-green theme);
4. Runs the first solution;
5. Saves `ParaMH.gh` into a `ParaMH` folder on your **Desktop**;
6. Opens the dashboard on the Grasshopper canvas.

A final message box “✅ ParaMH installation complete!” confirms success.

## <a name="three-steps"></a>4) Open the file in Grasshopper — 3 steps

This is the classic workflow for parametric-maker plugins (as seen in the tutorial videos):

### Step 1 of 3 — Open Grasshopper

In the Rhino command line, type:

```text
Grasshopper
```

and press **Enter** to open the Grasshopper window.

### Step 2 of 3 — Go to the File menu

Once the Grasshopper window opens, choose **File > Open Document** (shortcut: `Ctrl+O`).

### Step 3 of 3 — Open the file

Navigate to the `ParaMH` folder on your **Desktop**, select `ParaMH.gh` and click **Open**.

## <a name="usage"></a>5) Using the dashboard

### Dashboard layout

- **Header + quick-guide panels** — top of the canvas.
- **Inputs & settings group** — 8 Persian-labelled sliders (floors, floor height, base width/depth, twist, taper, panel count, slab thickness).
- **Geometry & modeling group** — the full native component chain: `Range` to `Cull Index`.
- **Charts & analysis group** — total building height and total facade panel count.

### Important notes

- Any slider change updates the model **live**.
- The tiny sliders named `1`, `-1`, `0` and `pi/180` are **system constants** — do not modify them.
- Outputs are visible in the Rhino viewport (Shaded or Wireframe); use a Perspective view for the best look.

## <a name="saving"></a>6) Saving, copying and sharing

- **Save your project:** use **File > Save Document** in Grasshopper.
- **Multiple variants:** duplicate `ParaMH.gh` and tweak each copy.
- **Sharing:** send the `.gh` file to colleagues — they only need Rhino/Grasshopper, no extra plugins.

## <a name="trouble"></a>7) Troubleshooting

| Problem | Solution |
| --- | --- |
| “component not found” message | Open and close Grasshopper once, then run the installer again |
| Auto-open did not happen | Use the manual steps (section 4) — they always work |
| Model is empty | Nudge any slider to recompute the solution |
| Python error on execution | Report the error text plus your Rhino version in [Issues](https://github.com/MohammadHasan80/ParaMH/issues) |
| Nothing opens in Rhino 8 | Use the built-in `RunPythonScript` command (not the Python 3 script editor) |

## <a name="uninstall"></a>8) Uninstalling

ParaMH installs nothing into the OS or Rhino itself. Simply:

1. Delete the `ParaMH` folder on your Desktop;
2. Delete any `.gh` copies you saved elsewhere.

That is it!
