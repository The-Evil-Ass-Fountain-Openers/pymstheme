import os

class cls:
    def __init__(self):
        self.metrics = None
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
            "inactivecaptiontext": "192,192,192"
        }

    def formatrgb(self, string):
        return string.replace(" ", ",")

    def getmetric(self, string, typ="sysmetrics"):
        # todo: return metric if in msstyles, else return matching value from windows 98
        if string in self.metrics[typ]["normal"]:
            return self.formatrgb(self.metrics[typ]["normal"][string])
        else:
            return self.fallback[string]

    def generate(self, sysmetrics, name, filename):
        with open(os.path.expanduser("~/.local/share/color-schemes/%s.colors" % filename), "w") as fp:
            self.metrics = sysmetrics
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
            result.append("BackgroundAlternate=" + self.getmetric("light3d"))
            result.append("BackgroundNormal=" + self.getmetric("btnface"))
            result.append("DecorationFocus=" + self.getmetric("highlight"))
            result.append("DecorationHover=" + self.getmetric("highlight")) # todo
            result.append("ForegroundActive=" + self.getmetric("highlight"))
            result.append("ForegroundInactive=" + self.getmetric("highlight")) # todo - 140?
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=198,92,0")
            result.append("ForegroundNormal=" + self.getmetric("btntext"))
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
            result.append("BackgroundAlternate=" + self.getmetric("highlight"))
            result.append("BackgroundNormal=" + self.getmetric("highlight"))
            result.append("DecorationFocus=" + self.getmetric("highlight"))
            result.append("DecorationHover=" + self.getmetric("highlight")) # todo
            result.append("ForegroundActive=" + self.getmetric("highlighttext"))
            result.append("ForegroundInactive=" + self.getmetric("highlighttext")) #todo
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=176,55,69")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.getmetric("highlighttext"))
            result.append("ForegroundPositive=23,104,57")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Tooltip]")
            result.append("BackgroundAlternate=77,77,77")
            result.append("BackgroundNormal=" + self.getmetric("infobk"))
            result.append("DecorationFocus=" + self.getmetric("highlight"))
            result.append("DecorationHover=" + self.getmetric("highlight")) # todo
            result.append("ForegroundActive=" + self.getmetric("highlight"))
            result.append("ForegroundInactive=" + self.getmetric("highlight")) #todo
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=176,55,69")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.getmetric("infotext"))
            result.append("ForegroundPositive=23,104,57")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:View]")
            result.append("BackgroundAlternate=" + self.getmetric("light3d")) # todo - 247?
            result.append("BackgroundNormal=" + self.getmetric("window"))
            result.append("DecorationFocus=" + self.getmetric("highlight"))
            result.append("DecorationHover=" + self.getmetric("highlight")) # todo
            result.append("ForegroundActive=" + self.getmetric("highlight"))
            result.append("ForegroundInactive=" + self.getmetric("highlight")) # todo - 140?
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.getmetric("windowtext"))
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:window]")
            result.append("BackgroundAlternate=" + self.getmetric("light3d"))
            result.append("BackgroundNormal=" + self.getmetric("btnface"))
            result.append("DecorationFocus=" + self.getmetric("highlight"))
            result.append("DecorationHover=" + self.getmetric("highlight")) # todo
            result.append("ForegroundActive=" + self.getmetric("highlight"))
            result.append("ForegroundInactive=" + self.getmetric("highlight")) # todo - 140?
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.getmetric("windowtext"))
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
            result.append("activeBackground=" + self.getmetric("activecaption"))
            result.append("activeBlend=" + self.getmetric("gradientactivecaption"))
            result.append("activeForeground=" + self.getmetric("captiontext"))
            result.append("inactiveBackground=" + self.getmetric("inactivecaption"))
            result.append("inactiveBlend=" + self.getmetric("gradientinactivecaption"))
            result.append("inactiveForeground=" + self.getmetric("inactivecaptiontext"))
            fp.write("\n".join(result))
