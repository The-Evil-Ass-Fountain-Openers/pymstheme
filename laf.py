import os
import sys
from PIL import Image
import math
import subprocess
import shutil
import json

class laf:
    def getCustom(self, metric, context):
        filename = metric[context]
        if not filename:
            raise FileNotFoundError("Could not find %s BITMAP in msstyles" % context)
        # FIXME: Can we extract them all in 1 fell swoop?
        if os.path.isfile(self.tmpdir + "/BITMAP/" + filename):
            return filename
        p = subprocess.Popen(['/usr/bin/wrestool', '--extract', '--type', "Bitmap", '--name', filename, '--output', self.tmpdir + "/BITMAP/" + filename, sys.argv[1]])
        p.communicate()
        if "glyphtransparent" in metric:
            trans="rgb(255,0,255)"
            subprocess.Popen(["/usr/bin/mogrify", "-format", "png", "-transparent", trans, self.tmpdir + "/BITMAP/" + filename]).wait()
        else:
            subprocess.Popen(["/usr/bin/mogrify", "-format", "png", self.tmpdir + "/BITMAP/" + filename]).wait()
        os.remove(self.tmpdir + "/BITMAP/" + filename)
        shutil.move(self.tmpdir + "/BITMAP/%s.png" % filename, self.tmpdir + "/BITMAP/" + filename)
        return filename


    def getGlyphs(self, metric):
        i = 0
        while True:
            if "imagefile" + i in metric:
                i += 1
            else:
                return i

    def getGlyph(self, metric, maxh, maxw, slices):
        i = 1
        glyph = None
        while True:
            if "imagefile" + str(i) in metric:
                ii = self.getCustom(metric, "imagefile" + str(i))
                ii = Image.open(self.tmpdir + "/BITMAP/" + ii)
                w, h = ii.size
                h = int(h / slices)
                ii = ii.crop((0, 0, w, h))
                if i == 1 and (h > maxh or w > maxw):
                    # Shrink the glyph if the titlebutton is tinier than the tiniest glyph
                    ii = ii.resize((maxw, maxh), Image.NEAREST)
                    return ii
                elif h > maxh or w > maxw:
                    return glyph
                else:
                    glyph = ii # Try larger sizes
                    i += 1
            else:
                return glyph # Ran out of glyphs.



    def generatepreview(self, metrics, palette, tbtm, tools):
        winbg = palette["btnface"].split(",")
        bgcolor = palette["desktop"].split(",")
        tbarsize = int(metrics["sysmetrics"]["normal"]["captionbarheight"])
        tbtnsize = tbarsize - 4

        result = Image.new("RGBA", (240, 148), (int(bgcolor[0]), int(bgcolor[1]), int(bgcolor[2])))
        dextop = Image.new(mode="RGBA", size=(240, 148))
        btns = Image.new(mode="RGBA", size=(240, 148))
        glyphs = Image.new(mode="RGBA", size=(240, 148))
        windoww = 186
        windowh = 87

        # Generate the window preview
        # Get the titlebar textures and chop off their inactive states
        tbartop = tools.getbitmap("window.caption")
        tbartopsiz = tools.getmargins("window.caption", "sizingmargins")
        tbartopcnt = tools.getmargins("window.caption", "contentmargins")
        tbartopcap = tools.getmargins("window.caption", "captionmargins")
        slices = int(metrics["window.caption"]["normal"]["imagecount"])
        # FIXME: check imagelayout (horizontal or vertical)

        tbartop = Image.open(self.tmpdir + "/BITMAP/" + tbartop)
        w, h = tbartop.size
        h = h / slices
        tbartop = tbartop.crop((0, 0, w, h))

        tbarrgt = tools.getbitmap("window.frameright")
        tbarrgtsiz = tools.getmargins("window.frameright", "sizingmargins")
        slices = int(metrics["window.frameright"]["normal"]["imagecount"])

        tbarrgt = Image.open(self.tmpdir + "/BITMAP/" + tbarrgt)
        w, h = tbarrgt.size
        h = h / slices
        tbarrgt = tbarrgt.crop((0, 0, w, h))


        # Titlebar buttons
        # For some reason, XP adds 1px extra around the glyphs?
        close = tools.getbitmap("window.closebutton")
        closesiz = tools.getmargins("window.closebutton", "sizingmargins")
        closecnt = tools.getmargins("window.closebutton", "contentmargins")
        h = tbtnsize - closecnt[2] - closecnt[3] - 1
        w = tbtnsize - closecnt[0] - closecnt[1] - 1
        slices = int(metrics["window.closebutton"]["normal"]["imagecount"])
        closeglyph = self.getGlyph(metrics["window.closebutton"]["normal"], h, w, slices)

        close = Image.open(self.tmpdir + "/BITMAP/" + close)
        w, h = close.size
        h = h / slices
        close = close.crop((0, 0, w, h))
        close = tools.changeheight(close, tbtnsize, closesiz[2], closesiz[3])
        close = tools.changewidth(close, tbtnsize, closesiz[0], closesiz[1])

        maxi = tools.getbitmap("window.maxbutton")
        maxisiz = tools.getmargins("window.maxbutton", "sizingmargins")
        maxicnt = tools.getmargins("window.maxbutton", "contentmargins")
        h = tbtnsize - maxicnt[2] - maxicnt[3] - 1
        w = tbtnsize - maxicnt[0] - maxicnt[1] - 1
        slices = int(metrics["window.maxbutton"]["normal"]["imagecount"])
        maxiglyph = self.getGlyph(metrics["window.maxbutton"]["normal"], h, w, slices)

        maxi = Image.open(self.tmpdir + "/BITMAP/" + maxi)
        w, h = maxi.size
        h = h / slices
        maxi = maxi.crop((0, 0, w, h))
        maxi = tools.changeheight(maxi, tbtnsize, maxisiz[2], maxisiz[3])
        maxi = tools.changewidth(maxi, tbtnsize, maxisiz[0], maxisiz[1])

        mini = tools.getbitmap("window.minbutton")
        minisiz = tools.getmargins("window.minbutton", "sizingmargins")
        minicnt = tools.getmargins("window.minbutton", "contentmargins")
        h = tbtnsize - minicnt[2] - minicnt[3] - 1
        w = tbtnsize - minicnt[0] - minicnt[1] - 1
        slices = int(metrics["window.minbutton"]["normal"]["imagecount"])
        miniglyph = self.getGlyph(metrics["window.minbutton"]["normal"], h, w, slices)

        mini = Image.open(self.tmpdir + "/BITMAP/" + mini)
        w, h = mini.size
        h = h / slices
        mini = mini.crop((0, 0, w, h))
        mini = tools.changeheight(mini, tbtnsize, minisiz[2], minisiz[3])
        mini = tools.changewidth(mini, tbtnsize, minisiz[0], minisiz[1])


        # Size everything to expected dimensions
        # Titlebar
        #tbarfnt = int(self.metrics["sysmetrics"]["normal"]["captionfont"].split(", ")[1]) # font size in pt
        tbarfnt = 10 # From STRING TABLE
        tbarfnt = math.ceil(tbarfnt * (96/72)) # 96 DPI

        h = tbartopcnt[2] + max(tbarfnt, tbarsize + 3) + tbartopcnt[3]
        tbartop = tools.changewidth(tbartop, windoww, tbartopsiz[0], tbartopsiz[1])
        print(tbartop, h, tbartopsiz[2], tbartopsiz[3])
        # tbartop = tools.changeheight(tbartop, h, max(tbartopsiz[2], 1), max(tbartopsiz[3], 1))
        # FIXME: Shrink margins if larger than the target height
        tbartop = tools.changeheight(tbartop, h, 7, 1)

        w = 3
        # tbarrgt = tools.changewidth(tbarrgt, w, tbarrgtsiz[0], tbarrgtsiz[1])
        tbarrgt = tools.changewidth(tbarrgt, w, 1, 1)
        tbarrgt = tools.changeheight(tbarrgt, windowh, max(1, tbarrgtsiz[2]), max(1, tbarrgtsiz[3]))

        # Paste the window body
        window = Image.new("RGBA", (windoww, windowh), (int(winbg[0]), int(winbg[1]), int(winbg[2])))
        dextop.paste(window, (-16 - w, 32 + h))

        # Paste the window parts and the panel
        dextop.paste(tbartop, (-16, 32))
        dextop.paste(tbarrgt, (-16 + windoww - w, 32 + h))

        x = -16 + windoww - tbartopcap[1] - 2 - tbtnsize
        y = 32 + int((h / 2) - (tbtnsize / 2)) + 1
        btns.paste(close, (x, y))
        w2, h2 = closeglyph.size
        glyphs.paste(closeglyph, (x + round((tbtnsize / 2) - (w2 / 2)), y + round((tbtnsize / 2) - (w2 / 2))))

        x = x - 2 - tbtnsize
        y = 32 + int((h / 2) - (tbtnsize / 2)) + 1
        btns.paste(maxi, (x, y))
        w2, h2 = maxiglyph.size
        glyphs.paste(maxiglyph, (x + round((tbtnsize / 2) - (w2 / 2)), y + round((tbtnsize / 2) - (w2 / 2))))

        x = x - 2 - tbtnsize
        y = 32 + int((h / 2) - (tbtnsize / 2)) + 1
        btns.paste(mini, (x, y))
        w2, h2 = miniglyph.size
        glyphs.paste(miniglyph, (x + round((tbtnsize / 2) - (w2 / 2)), y + round((tbtnsize / 2) - (w2 / 2))))

        btns = Image.alpha_composite(btns, glyphs)
        dextop = Image.alpha_composite(dextop, btns)

        # and finally the Taskbar.
        w, h = tbtm.size
        dextop.paste(tbtm, (0, 148 - h))
        result = Image.alpha_composite(result, dextop)
        return result


    def __init__(self, tmpdir):
        self.tmpdir = tmpdir


    def generate(self, metrics, name, filename, palette, tools, tbtm, tbarheight):
        # Generate Global Theme folder
        os.mkdir(self.tmpdir + "/laf")
        with open(os.path.expanduser(self.tmpdir + "/laf/metadata.json"), "w") as fp:
            result = {
                "KPackageStructure": "Plasma/LookAndFeel",
                "KPlugin": {
                    "Authors": [
                        {
                            "Name": "Microsoft Corporation"
                        }
                    ],
                    "Category": "",
                    "Description": "tbd",
                    "Id": filename,
                    "Name": name
                },
                "X-Plasma-API": "5.0"
            }
            fp.write(json.dumps(result, indent=4))

        os.mkdir(self.tmpdir + "/laf/contents")
        os.mkdir(self.tmpdir + "/laf/contents/layouts")
        os.mkdir(self.tmpdir + "/laf/contents/previews")

        # Generate the Global Theme's thumbnail
        preview = self.generatepreview(metrics, palette, tbtm, tools)
        preview.save(self.tmpdir + "/laf/contents/previews/preview.png", format="PNG")


        # Create the configs for the new Global Theme
        with open(os.path.expanduser(self.tmpdir + "/laf/contents/defaults"), "w") as fp:
            result = ["[kdeglobals][KDE]"]
            result.append("widgetStyle=Windows")
            result.append("")
            result.append("[kdeglobals][General]")
            result.append("ColorScheme=" + filename)
            result.append("")
            result.append("[kdeglobals][Icons]")
            result.append("Theme=breeze")
            result.append("")
            result.append("[plasmarc][Theme]")
            result.append("name=" + filename)
            result.append("")
            result.append("[kcminputrc][Mouse]")
            result.append("cursorTheme=DMZ-White")
            result.append("")
            result.append("[kwinrc][org.kde.kdecoration2]")
            result.append("library=org.kde.kwin.aurorae")
            result.append("theme=kwin4_decoration_qml_redmond")
            fp.write("\n".join(result))

        with open(os.path.expanduser(self.tmpdir + "/laf/contents/layouts/defaults"), "w") as fp:
            result = ["[kwinrc][org.kde.kdecoration2]"]
            result.append("ButtonsOnLeft=M")
            result.append("ButtonsOnRight=IAX")
            fp.write("\n".join(result))

        with open(os.path.expanduser(self.tmpdir + "/laf/contents/layouts/org.kde.plasma.desktop-layout.js"), "w") as fp:
            result = ["var panel = new Panel"]
            result.append("panel.height = " + str(tbarheight))
            result.append("")
            result.append('panel.addWidget("org.kde.plasma.kickoff")')
            result.append('panel.addWidget("org.kde.plasma.showdesktop")')
            result.append('panel.addWidget("org.kde.plasma.taskmanager")')
            result.append('panel.addWidget("org.kde.plasma.marginsseparator")')
            result.append("")
            result.append('panel.addWidget("org.kde.plasma.kimpanel")')
            result.append("")
            result.append('panel.addWidget("org.kde.plasma.systemtray")')
            result.append('panel.addWidget("org.kde.plasma.digitalclock")')
            fp.write("\n".join(result))

        if os.path.exists(os.path.expanduser("~/.local/share/plasma/look-and-feel/" + filename)):
            shutil.rmtree(os.path.expanduser("~/.local/share/plasma/look-and-feel/" + filename))
        shutil.move(self.tmpdir + "/laf", os.path.expanduser("~/.local/share/plasma/look-and-feel/" + filename))

