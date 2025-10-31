import os
import sys
import subprocess
from PIL import Image
import math
import shutil

class pstyl:
    def __init__(self, tmpdir):
        self.metrics = None
        os.mkdir(tmpdir + "/BITMAP")
        self.tmpdir = tmpdir
        os.mkdir(self.tmpdir + "/Texture") # FIXME
        pass #FIXME: what are we gonna do if textures are missing?

    def getfg(self, context):
        return self.metrics[context]["normal"]["textcolor"].replace(" ", ",")

    def getmargins(self, context, typ):
        res = self.metrics[context]["normal"][typ].split(", ")
        for x, i in enumerate(res):
            res[x] = int(i)
        return res

    def getbmppath(self, val):
        return val.upper().replace("\\", "_").replace(".", "_")

    def getbitmap(self, idn):
        # FIXME: Can we extract them all in 1 fell swoop?
        if os.path.isfile(self.tmpdir + "/BITMAP/" + idn):
            return
        p = subprocess.Popen(['/usr/bin/wrestool', '--extract', '--type', "Bitmap", '--name', idn, '--output', self.tmpdir + "/BITMAP/" + idn, sys.argv[1]])
        p.communicate()
        image = Image.open(self.tmpdir + "/BITMAP/" + idn).save(self.tmpdir + "/BITMAP/" + idn, format="PNG")
        subprocess.Popen(["/usr/bin/mogrify", "-transparent", "#ff00ff", "-transparent", "#ff0000", self.tmpdir + "/BITMAP/" + idn]).wait()

    def generate(self, metrics, name, filename):
        # Note: L R T B, image/sizing margins = margin for texture's edge, content margins = margins surrounding the thing's children
        self.metrics = metrics
        # assemble Start Button data
        strtbtnsiz = self.getmargins("start::button", "sizingmargins")
        strtbtncnt = self.getmargins("start::button", "contentmargins")
        strtbtnbmp = self.metrics["start::button"]["normal"]["imagefile"]
        strtbtnslices = int(self.metrics["start::button"]["normal"]["imagecount"])
        # FIXME: check imagelayout (horizontal or vertical)

        self.getbitmap(strtbtnbmp)

        # assemble Taskbar data
        #  bottom
        tbarbtmsiz = self.getmargins("taskbar.backgroundbottom", "sizingmargins")
        #tbarbtmcnt = self.getmargins("taskbar.backgroundbottom", "contentmargins")
        tbarbtmbmp = self.metrics["taskbar.backgroundbottom"]["normal"]["imagefile"]
        self.getbitmap(tbarbtmbmp)

        #  top
        tbartopsiz = self.getmargins("taskbar.backgroundtop", "sizingmargins")
        #tbartopcnt = self.getmargins("taskbar.backgroundtop", "contentmargins")
        tbartopbmp = self.metrics["taskbar.backgroundtop"]["normal"]["imagefile"]
        self.getbitmap(tbartopbmp)

        #  left
        tbarlefsiz = self.getmargins("taskbar.backgroundleft", "sizingmargins")
        #tbarlefcnt = self.getmargins("taskbar.backgroundleft", "contentmargins")
        tbarlefbmp = self.metrics["taskbar.backgroundleft"]["normal"]["imagefile"]
        self.getbitmap(tbarlefbmp)

        #  right
        tbarrigsiz = self.getmargins("taskbar.backgroundright", "sizingmargins")
        #tbarrigcnt = self.getmargins("taskbar.backgroundright", "contentmargins")
        tbarrigbmp = self.metrics["taskbar.backgroundright"]["normal"]["imagefile"]
        self.getbitmap(tbarrigbmp)

        # assemble Tray data
        #  horizontal
        trayhorsiz = self.getmargins("traynotifyhoriz::traynotify.background", "sizingmargins")
        trayhorcnt = self.getmargins("traynotifyhoriz::traynotify.background", "contentmargins")
        trayhorbmp = self.metrics["traynotifyhoriz::traynotify.background"]["normal"]["imagefile"]
        self.getbitmap(trayhorbmp)

        #  vertical
        trayversiz = self.getmargins("traynotifyvert::traynotify.background", "sizingmargins")
        trayvercnt = self.getmargins("traynotifyvert::traynotify.background", "contentmargins")
        trayverbmp = self.metrics["traynotifyvert::traynotify.background"]["normal"]["imagefile"]
        self.getbitmap(trayverbmp)

        #  colour palette
        tbarfg = self.getfg("taskbar::toolbar")

        # Figure out a defacto height for the Start Button
        # Note: We're making the tray have the Taskbar's size for the texturing
        #strtfntheight = int(self.metrics["start::button"]["normal"]["font"].split(", ")[1]) # font size in pt
        strtfntheight = 20 # From STRING TABLE
        strtfntheight = max(20, math.ceil(strtfntheight * (96/72))) # 96 DPI
        strtheight = strtbtncnt[2] + strtfntheight + strtbtncnt[3]
        print(strtfntheight, strtheight, strtbtncnt)

        # Reduce the Start Button texture
        image = Image.open(self.tmpdir + "/BITMAP/" + strtbtnbmp)
        w, h = image.size
        h = h / strtbtnslices
        image.crop((0, 0, w, h)).save(self.tmpdir + "/BITMAP/" + strtbtnbmp, format="PNG")

        # FIXME: if the start button isn't tall enough, we need to stretch it down.

        # Split up textures
        #os.mkdir(self.tmpdir + "/Texture") FIXME

        fade1 = 58
        fadeend1 = 144 # Start
        fade2 = 98
        fadeend2 = 334 # Tray

        transfactor = (fadeend1 - fade1) / 100
        image = Image.open(self.tmpdir + "/BITMAP/" + tbarbtmbmp)
        tbarw, h = image.size
        leftslice = image.crop((tbartopsiz[0], 0, tbartopsiz[0] + 1, h))
        rightslice = image.crop((tbarw - tbartopsiz[1] - 1, 0, tbarw - tbartopsiz[1], h))

        taskbarh = h

        # Create Start Button's left piece

        startbtn = Image.open(self.tmpdir + "/BITMAP/" + strtbtnbmp)
        startw, h = startbtn.size
        startw = startw - strtbtnsiz[1]
        startbtn = startbtn.crop((0, 0, startw, h))

        # Create fade gradient
        startbtnslice = startbtn.crop((startw - 1, 0, startw, h))
        startbtnslice = startbtnslice.resize((fadeend1 - fade1, h), Image.NEAREST)
        fade = Image.linear_gradient('L').rotate(-90).resize((fadeend1 - fade1, h))
        startbtnslice.putalpha(fade)

        # Shrink texture width if it's too wide
        if startw > fade1:
            startbtn = startbtn.resize((fade1, h), Image.NEAREST)
            startw = fade1
        # Add filler to the texture if it's too slim
        if startw < fade1:
            startbtn = startbtn

        tray = Image.open(self.tmpdir + "/BITMAP/" + trayhorbmp)
        w, h = tray.size
        trayw = w - trayhorsiz[0]
        tray = tray.crop((trayhorsiz[0], 0, w, h))

        trayslice = tray.crop((0, 0, 1, h))
        trayslice = trayslice.resize((fadeend2 - fade2, h), Image.NEAREST)
        fade = Image.linear_gradient('L').rotate(90).resize((fadeend2 - fade2, h))
        trayslice.putalpha(fade)

        # Shrink texture width if it's too wide
        if trayw > fade2:
            tray = tray.resize((fade2, h), Image.NEAREST)
            trayw = fade2

        # Create base layer
        fullwidth = fadeend1 + tbarw + fadeend2
        panelbg = Image.new(mode="RGBA", size=(fullwidth, taskbarh))
        panelbg.paste(image, (fadeend1, 0))

        # Create left section
        paneltx = Image.new(mode="RGBA", size=(fullwidth, taskbarh))
        paneltx.paste(startbtn, (0, 0))
        paneltx.paste(startbtnslice, (startw, 0))

        paneltx.paste(tray, (fullwidth - trayw, 0))
        paneltx.paste(trayslice, (fullwidth - trayw - fadeend2 + fade2, 0))

        # Fill in gaps
        leftslice = leftslice.resize((fadeend1, taskbarh), Image.NEAREST)
        panelbg.paste(leftslice, (0, 0))
        rightslice = rightslice.resize((fadeend2, taskbarh), Image.NEAREST)
        panelbg.paste(rightslice, (fadeend1 + tbarw, 0))

        panelbg = Image.alpha_composite(panelbg, paneltx)
        panelbg.save(self.tmpdir + "/Texture/test"+filename, format="PNG")
