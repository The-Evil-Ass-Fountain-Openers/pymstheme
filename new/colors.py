import shutil, os, colorsys

from PIL import Image #FIXME

class colors:
    def __init__(self, tmpdir, metrics):
        self.tmpdir = tmpdir
        self.fallback = {
            "light3d": "223,223,223",
            "btnface": "192,192,192",
            "btntext": "0,0,0",
            "highlight": "0,0,128",
            "highlighttext": "255,255,255",
            "infobk": "255,255,225",
            "infotext": "0,0,0",
            "window": "255,255,255",
            "windowtext": "0,0,0",
            "activecaption": "0,0,128",
            "gradientactivecaption": "16,132,208",
            "captiontext": "255,255,255",
            "inactivecaption": "128,128,128",
            "gradientinactivecaption": "181,181,181",
            "inactivecaptiontext": "192,192,192",
            "desktop": "58,110,165"
        }

        self.palette = {
            "light3d": self.getmetric(metrics, "light3d"),
            "btnface": self.getmetric(metrics, "btnface"),
            "btntext": self.getmetric(metrics, "btntext"),
            "highlight": self.getmetric(metrics, "highlight"),
            "highlighttext": self.getmetric(metrics, "highlighttext"),
            "infobk": self.getmetric(metrics, "infobk"),
            "infotext": self.getmetric(metrics, "infotext"),
            "window": self.getmetric(metrics, "window"),
            "windowtext": self.getmetric(metrics, "windowtext"),
            "activecaption": self.getmetric(metrics, "activecaption"),
            "gradientactivecaption": self.getmetric(metrics, "gradientactivecaption"),
            "captiontext": self.getmetric(metrics, "captiontext"),
            "inactivecaption": self.getmetric(metrics, "inactivecaption"),
            "gradientinactivecaption": self.getmetric(metrics, "gradientinactivecaption"),
            "inactivecaptiontext": self.getmetric(metrics, "inactivecaptiontext"),
            "desktop": self.getmetric(metrics, "background")
        }
        self.filename = None
        self.genpath = None

    def getmetric(self, metrics, string):
        if string in metrics["sysmetrics"]["normal"]:
            return self.formatrgb(metrics["sysmetrics"]["normal"][string])
        else:
            return self.fallback[string]

    def generate(self, intname, name):
        self.genpath = self.tmpdir + "/theme.colors"
        self.filename = intname

        islight = self.islight(self.palette["btnface"])
        hover = self.colormix(self.palette["highlight"], self.palette["highlighttext"], 0.5)

        if islight:
            compalt = "59,64,69"
            compnorm = "49,54,59"
            compfocus = "30,146,255"
            comphover = "61,174,230"
            compactive = "147,206,233"
            compinactive = "175,176,179"
            complink = "61,174,230"
            compneg = "231,76,60"
            compneu = "253,188,75"
            compnor = "239,240,241"
            comppos = "46,204,113"
            compvis = "61,174,230"
        else:
            compalt = "30,87,116"
            compnorm = "32,35,38"
            compfocus = "61,174,233"
            comphover = "61,174,233"
            compactive = "64,174,233"
            compinactive = "161,169,177"
            complink = "29,153,243"
            compneg = "218,68,83"
            compneu = "246,116,0"
            compnor = "239,240,241"
            comppos = "252,252,252"
            compvis = "155,89,182"

        selectinactive = self.colormix(self.palette["highlight"], self.palette["highlighttext"], 0.45)

        tooltipinactive = self.colormix(self.palette["infobk"], self.palette["infotext"], 0.45)

        viewinactive = self.colormix(self.palette["window"], self.palette["windowtext"], 0.45)
        viewalt = self.colormix(self.palette["window"], self.palette["windowtext"], 0.03) # 8 / 255 = 0.03...

        wininactive = self.colormix(self.palette["btnface"], self.palette["btntext"], 0.45)

        with open(self.genpath, "w") as fp:
            result = ["[ColorEffects:Disabled]"]
            result.append("Color=56,56,56")
            result.append("ColorAmount=0")
            result.append("ColorEffect=0")
            result.append("ContrastAmount=0.65")
            result.append("ContrastEffect=1")
            result.append("IntensityAmount=0.1")
            result.append("IntensityEffect=2")
            result.append("")
            result.append("[ColorEffects:Inactive]")
            result.append("ChangeSelectionColor=true")
            result.append("Color=112,111,110")
            result.append("ColorAmount=0.025")
            result.append("ColorEffect=2")
            result.append("ContrastAmount=0.1")
            result.append("ContrastEffect=2")
            result.append("Enable=false")
            result.append("IntensityAmount=0")
            result.append("IntensityEffect=0")
            result.append("")
            result.append("[Colors:Button]")
            result.append("BackgroundAlternate=" + self.palette["light3d"])
            result.append("BackgroundNormal=" + self.palette["btnface"])
            result.append("DecorationFocus=" + self.palette["highlight"])
            result.append("DecorationHover=" + hover)
            result.append("ForegroundActive=" + self.palette["highlight"])
            result.append("ForegroundInactive=" + wininactive)
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=198,92,0")
            result.append("ForegroundNormal=" + self.palette["btntext"])
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Complementary]")
            result.append("BackgroundAlternate=" + compalt)
            result.append("BackgroundNormal=" + compnorm)
            result.append("DecorationFocus=" + compfocus)
            result.append("DecorationHover=" + comphover)
            result.append("ForegroundActive=" + compactive)
            result.append("ForegroundInactive=" + compinactive)
            result.append("ForegroundLink=" + complink)
            result.append("ForegroundNegative=" + compneg)
            result.append("ForegroundNeutral=" + compneu)
            result.append("ForegroundNormal=" + compnor)
            result.append("ForegroundPositive=" + comppos)
            result.append("ForegroundVisited=" + compvis)
            result.append("")
            result.append("[Colors:Selection]")
            result.append("BackgroundAlternate=" + self.palette["highlight"])
            result.append("BackgroundNormal=" + self.palette["highlight"])
            result.append("DecorationFocus=" + self.palette["highlight"])
            result.append("DecorationHover=" + hover)
            result.append("ForegroundActive=" + self.palette["highlighttext"])
            result.append("ForegroundInactive=" + selectinactive)
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=176,55,69")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.palette["highlighttext"])
            result.append("ForegroundPositive=23,104,57")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Tooltip]")
            result.append("BackgroundAlternate=77,77,77")
            result.append("BackgroundNormal=" + self.palette["infobk"])
            result.append("DecorationFocus=" + self.palette["highlight"])
            result.append("DecorationHover=" + hover)
            result.append("ForegroundActive=" + self.palette["highlight"])
            result.append("ForegroundInactive=" + tooltipinactive)
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=176,55,69")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.palette["infotext"])
            result.append("ForegroundPositive=23,104,57")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:View]")
            result.append("BackgroundAlternate=" + viewalt)
            result.append("BackgroundNormal=" + self.palette["window"])
            result.append("DecorationFocus=" + self.palette["highlight"])
            result.append("DecorationHover=" + hover)
            result.append("ForegroundActive=" + self.palette["highlight"])
            result.append("ForegroundInactive=" + viewinactive)
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.palette["windowtext"])
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Window]")
            result.append("BackgroundAlternate=" + self.palette["light3d"])
            result.append("BackgroundNormal=" + self.palette["btnface"])
            result.append("DecorationFocus=" + self.palette["highlight"])
            result.append("DecorationHover=" + hover)
            result.append("ForegroundActive=" + self.palette["highlight"])
            result.append("ForegroundInactive=" + wininactive)
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.palette["windowtext"])
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[General]")
            result.append("ColorScheme=" + intname)
            result.append("Name=" + name)
            result.append("shadeSortColumn=true")
            result.append("")
            result.append("[KDE]")
            result.append("contrast=4")
            result.append("")
            result.append("[WM]")
            result.append("activeBackground=" + self.palette["activecaption"])
            result.append("activeBlend=" + self.palette["gradientactivecaption"])
            result.append("activeForeground=" + self.palette["captiontext"])
            result.append("inactiveBackground=" + self.palette["inactivecaption"])
            result.append("inactiveBlend=" + self.palette["gradientinactivecaption"])
            result.append("inactiveForeground=" + self.palette["inactivecaptiontext"])
            fp.write("\n".join(result))

    def islight(self, c):
        rgb = self.intrgb(c.split(","))
        # True: Light
        # False: Dark
        lumi = .2126 * rgb[0] + .7152 * rgb[1] + .0722 * rgb[2]

        if lumi > 102:
            return True
        else:
            return False

    def formatrgb(self, string):
        return string.replace(" ", ",")

    def colormix(self, rgb, rgb2, amount):
        bg = self.intrgb(rgb.split(","))
        fg = self.intrgb(rgb2.split(","))

        # FIXME: This is INSANELY inefficient - need to figure out the base math for this.
        a1 = Image.new("RGBA", (1,1), (bg[0], bg[1], bg[2]))
        a2 = Image.new("RGBA", (1,1), (fg[0], fg[1], fg[2]))

        a2.putalpha(round(255 * amount))
        a1 = Image.alpha_composite(a1, a2)

        a1 = a1.load()
        a1 = a1[0, 0]
        return str(a1[0]) + "," + str(a1[1]) + "," + str(a1[2])

    def intrgb(self, rgb):
        rgb[0] = int(rgb[0])
        rgb[1] = int(rgb[1])
        rgb[2] = int(rgb[2])
        return rgb


    def install(self):
        target = os.path.expanduser("~/.local/share/color-schemes/%s.colors") % self.filename
        # Delete existing colour scheme if installed
        if os.path.isfile(target):
            os.remove(target)

        shutil.move(self.genpath, target)

        # Clear out redundant variable values
        self.genpath = None
        self.filename = None


