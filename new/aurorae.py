from . import tools
import os, shutil, json




class aurorae:
    def __init__(self, tmpdir, rsdta):
        self.tmpdir = tmpdir

        self.rsdta = rsdta
        self.filename = None
        self.genpath = None


    def generate(self, intname, name):
        self.genpath = self.tmpdir + "/aurorae"
        self.filename = intname

        os.mkdir(self.tmpdir + "/aurorae")
        os.mkdir(self.tmpdir + "/aurorae/contents")
        # Copy the template
        shutil.copytree(os.path.dirname(os.path.realpath(__file__)) + "/aurorae", self.tmpdir + "/aurorae/contents/ui")

        # Modify the template's variables
        with open(self.tmpdir + "/aurorae/contents/ui/main.qml") as fp:
            result = fp.read().splitlines()

        for i, line in enumerate(result):
            if line.startswith("    property bool leftText: "):
                # FIXME: Fail instantly if missing windowcaption?
                if "contentalignment" in self.rsdta["window.caption"]["normal"]:
                    if self.rsdta["window.caption"]["normal"]["contentalignment"].lower() == "center":
                        result[i] = "    property bool leftText: false"

            elif line.startswith("    property int captionButtons: "):
                result[i] = "    property int captionButtons: " + self.rsdta["sysmetrics"]["normal"]["captionbarheight"]

        with open(self.tmpdir + "/aurorae/contents/ui/main.qml", "w") as fp:
            fp.write("\n".join(result))


        # Create metadata for the theme
        with open(self.genpath + "/metadata.json", "w") as fp:
            result = {
                "KPackageStructure": "KWin/Decoration",
                "KPlugin": {
                    "Authors": [
                        {
                            "Name": "Microsoft Corporation"
                        }
                    ],
                    "Name": name,
                    "Description": "Converted with pymstheme",
                    "Id": intname,
                    "License": "GPL"
                },
                "X-KWin-Config-TranslationDomain": "aurorae"
            }
            fp.write(json.dumps(result, indent=4))


    def install(self):
        target = os.path.expanduser("~/.local/share/kwin/decorations/%s") % self.filename
        # Delete existing Aurorae Decoration if installed
        if os.path.isdir(target):
            shutil.rmtree(target)

        shutil.move(self.genpath, target)

        # Clear out redundant variable values
        self.genpath = None
        self.filename = None
