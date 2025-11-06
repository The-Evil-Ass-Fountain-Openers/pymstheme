import os

class cls:
    def formatrgb(self, string):
        return string.replace(" ", ",")

    def getmetric(self, metrics, string):
        if string in metrics["sysmetrics"]["normal"]:
            return self.formatrgb(metrics["sysmetrics"]["normal"][string])
        else:
            return self.fallback[string]

    def __init__(self):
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


    def palette(self, metrics):
        return {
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


    def generate(self, palette, name, filename):
        with open(os.path.expanduser("~/.local/share/color-schemes/%s.colors" % filename), "w") as fp:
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
            result.append("BackgroundAlternate=" + palette["light3d"])
            result.append("BackgroundNormal=" + palette["btnface"])
            result.append("DecorationFocus=" + palette["highlight"])
            result.append("DecorationHover=" + palette["highlight"]) # todo
            result.append("ForegroundActive=" + palette["highlight"])
            result.append("ForegroundInactive=" + palette["highlight"]) # todo - 140?
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=198,92,0")
            result.append("ForegroundNormal=" + palette["btntext"])
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Complementary]")
            result.append("BackgroundAlternate=59,64,69")
            result.append("BackgroundNormal=49,54,59")
            result.append("DecorationFocus=30,146,255")
            result.append("DecorationHover=61,174,230")
            result.append("ForegroundActive=147,206,233")
            result.append("ForegroundInactive=175,176,179")
            result.append("ForegroundLink=61,174,230")
            result.append("ForegroundNegative=231,76,60")
            result.append("ForegroundNeutral=253,188,75")
            result.append("ForegroundNormal=239,240,241")
            result.append("ForegroundPositive=46,204,113")
            result.append("ForegroundVisited=61,174,230")
            result.append("")
            result.append("[Colors:Selection]")
            result.append("BackgroundAlternate=" + palette["highlight"])
            result.append("BackgroundNormal=" + palette["highlight"])
            result.append("DecorationFocus=" + palette["highlight"])
            result.append("DecorationHover=" + palette["highlight"]) # todo
            result.append("ForegroundActive=" + palette["highlighttext"])
            result.append("ForegroundInactive=" + palette["highlighttext"]) #todo
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=176,55,69")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + palette["highlighttext"])
            result.append("ForegroundPositive=23,104,57")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Tooltip]")
            result.append("BackgroundAlternate=77,77,77")
            result.append("BackgroundNormal=" + palette["infobk"])
            result.append("DecorationFocus=" + palette["highlight"])
            result.append("DecorationHover=" + palette["highlight"]) # todo
            result.append("ForegroundActive=" + palette["highlight"])
            result.append("ForegroundInactive=" + palette["highlight"]) #todo
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=176,55,69")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + palette["infotext"])
            result.append("ForegroundPositive=23,104,57")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:View]")
            result.append("BackgroundAlternate=" + palette["light3d"]) # todo - 247?
            result.append("BackgroundNormal=" + palette["window"])
            result.append("DecorationFocus=" + palette["highlight"])
            result.append("DecorationHover=" + palette["highlight"]) # todo
            result.append("ForegroundActive=" + palette["highlight"])
            result.append("ForegroundInactive=" + palette["highlight"]) # todo - 140?
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + palette["windowtext"])
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Window]")
            result.append("BackgroundAlternate=" + palette["light3d"])
            result.append("BackgroundNormal=" + palette["btnface"])
            result.append("DecorationFocus=" + palette["highlight"])
            result.append("DecorationHover=" + palette["highlight"]) # todo
            result.append("ForegroundActive=" + palette["highlight"])
            result.append("ForegroundInactive=" + palette["highlight"]) # todo - 140?
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + palette["windowtext"])
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[General]")
            result.append("ColorScheme=" + filename)
            result.append("Name=" + name)
            result.append("shadeSortColumn=true")
            result.append("")
            result.append("[KDE]")
            result.append("contrast=4")
            result.append("")
            result.append("[WM]")
            result.append("activeBackground=" + palette["activecaption"])
            result.append("activeBlend=" + palette["gradientactivecaption"])
            result.append("activeForeground=" + palette["captiontext"])
            result.append("inactiveBackground=" + palette["inactivecaption"])
            result.append("inactiveBlend=" + palette["gradientinactivecaption"])
            result.append("inactiveForeground=" + palette["inactivecaptiontext"])
            fp.write("\n".join(result))
