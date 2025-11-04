import os
import subprocess
from PIL import Image
import sys
import shutil

class msTools:
    def __init__(self, tmpdir):
        self.tmpdir = tmpdir
        self.metrics = None


    def getmargins(self, context, typ):
        res = self.metrics[context]["normal"][typ].split(", ")
        for x, i in enumerate(res):
            res[x] = int(i)
        return res


    def getbitmap(self, idn):
        filename = self.metrics[idn]["normal"]["imagefile"]
        if not filename:
            raise FileNotFoundError("Could not find %s BITMAP in msstyles" % idn)
        # FIXME: Can we extract them all in 1 fell swoop?
        if os.path.isfile(self.tmpdir + "/BITMAP/" + filename):
            return filename
        p = subprocess.Popen(['/usr/bin/wrestool', '--extract', '--type', "Bitmap", '--name', filename, '--output', self.tmpdir + "/BITMAP/" + filename, sys.argv[1]])
        p.communicate()
        if "transparent" in self.metrics[idn]["normal"] and self.metrics[idn]["normal"]["transparent"] == "True":
            trans="rgb(255,0,255)"
            if "transparentcolor" in self.metrics[idn]["normal"]:
                trans = "rgb(%s)" % self.metrics[idn]["normal"]["transparentcolor"].replace(" ", ",")
            subprocess.Popen(["/usr/bin/mogrify", "-format", "png", "-transparent", trans, self.tmpdir + "/BITMAP/" + filename]).wait()
        else:
            subprocess.Popen(["/usr/bin/mogrify", "-format", "png", self.tmpdir + "/BITMAP/" + filename]).wait()
        os.remove(self.tmpdir + "/BITMAP/" + filename)
        shutil.move(self.tmpdir + "/BITMAP/%s.png" % filename, self.tmpdir + "/BITMAP/" + filename)
        return filename


    def changeheight(self, image, fullheight, topsizm, btmsizm):
        w, h = image.size
        if h == fullheight:
            return image # Don't bother if it is already the target size
        top = image.crop((0, 0, w, topsizm))
        btm = image.crop((0, h - btmsizm, w, h))
        ctr = image.crop((0, topsizm, w, h - btmsizm))

        ctr = ctr.resize((w, fullheight - topsizm - btmsizm), Image.NEAREST)

        image = Image.new(mode="RGBA", size=(w, fullheight))
        image.paste(top, (0, 0))
        image.paste(ctr, (0, topsizm))
        image.paste(btm, (0, fullheight - btmsizm))
        return image

    def changewidth(self, image, fullwidth, leftsizm, rightsizm):
        w, h = image.size
        if w == fullwidth:
            return image
        lft = image.crop((0, 0, leftsizm, h))
        rgt = image.crop((w - rightsizm, 0, w, h))
        ctr = image.crop((leftsizm, 0, w - rightsizm, h))

        ctr = ctr.resize((fullwidth - leftsizm - rightsizm, h), Image.NEAREST)

        image = Image.new(mode="RGBA", size=(fullwidth, h))
        image.paste(lft, (0, 0))
        image.paste(ctr, (leftsizm, 0))
        image.paste(rgt, (fullwidth - rightsizm, 0))
        return image


    def getclr(self, context, idn):
        return self.metrics[context]["normal"][idn].replace(" ", ",")

    def getsplitfg(self, context):
        result = self.metrics[context]["normal"]["textcolor"].split(" ")
        for x, i in enumerate(result):
            result[x] = int(i)
        return result


    def palettergb(self, palette):
        result = palette.split(",")
        for x, i in enumerate(result):
            result[x] = int(i)
        return result
