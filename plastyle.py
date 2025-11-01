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
        filename = self.metrics[idn]["normal"]["imagefile"]
        # FIXME: Can we extract them all in 1 fell swoop?
        if os.path.isfile(self.tmpdir + "/BITMAP/" + filename):
            return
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

    def resizeimg(self, image, fullheight, topsizm, btmsizm):
        w, h = image.size
        top = image.crop((0, 0, w, topsizm))
        btm = image.crop((0, h - btmsizm, w, h))
        ctr = image.crop((0, topsizm, w, h - btmsizm))

        ctr = ctr.resize((w, fullheight - topsizm - btmsizm), Image.NEAREST)

        image = Image.new(mode="RGBA", size=(w, fullheight))
        image.paste(top, (0, 0))
        image.paste(ctr, (0, topsizm))
        image.paste(btm, (0, fullheight - btmsizm))
        return image

    def extendimg(self, image, slic, maxwidth, backwards=False):
        if not backwards:
            w, h = image.size
            gap = maxwidth - w

            result = Image.new(mode="RGBA", size=(maxwidth, h))
            result.paste(image, (0, 0))

            dupe = slic.resize((gap, h), Image.NEAREST)
            result.paste(dupe, (w, 0))
            return result
        else:
            w, h = image.size
            gap = maxwidth - w

            result = Image.new(mode="RGBA", size=(maxwidth, h))
            dupe = slic.resize((gap, h), Image.NEAREST)
            result.paste(dupe, (0, 0))

            result.paste(image, (gap, 0))
            return result

    def fade(self, slic, degree, width):
        # chop slice into each pixel, get its transparency, then make a fade gradient whose max opacity matches, before stitching them back together
        strips = []
        data = slic.convert("RGBA").load()
        w, h = slic.size
        i = 0
        while i < h:
            strip = slic.crop((0, i, 1, i + 1))
            strip = strip.resize((width, h), Image.NEAREST)

            fade = Image.linear_gradient('L').rotate(degree).resize((width, h))

            strip.putalpha(fade)
            # Apply the image's opacity again
            if data[0, i][3] != 255:
                strip.putalpha(data[0, i][3])
            strips.append(strip)
            i+=1
        result = Image.new(mode="RGBA", size=(width, h))
        for i in range(0, h):
            result.paste(strips[i], (0, i))
        return result


    def generate(self, metrics, name, filename):
        # Note: L R T B, image/sizing margins = margin for texture's edge, content margins = margins surrounding the thing's children
        self.metrics = metrics
        # assemble Start Button data
        strtbtnsiz = self.getmargins("start::button", "sizingmargins")
        strtbtncnt = self.getmargins("start::button", "contentmargins")
        strtbtnbmp = self.getbitmap("start::button")
        strtbtnslices = int(self.metrics["start::button"]["normal"]["imagecount"])
        # FIXME: check imagelayout (horizontal or vertical)

        # assemble Taskbar data
        #  bottom
        tbarbtmsiz = self.getmargins("taskbar.backgroundbottom", "sizingmargins")
        #tbarbtmcnt = self.getmargins("taskbar.backgroundbottom", "contentmargins")
        tbarbtmbmp = self.getbitmap("taskbar.backgroundbottom")

        #  top
        tbartopsiz = self.getmargins("taskbar.backgroundtop", "sizingmargins")
        #tbartopcnt = self.getmargins("taskbar.backgroundtop", "contentmargins")
        tbartopbmp = self.getbitmap("taskbar.backgroundtop")

        #  left
        tbarlefsiz = self.getmargins("taskbar.backgroundleft", "sizingmargins")
        #tbarlefcnt = self.getmargins("taskbar.backgroundleft", "contentmargins")
        tbarlefbmp = self.getbitmap("taskbar.backgroundleft")

        #  right
        tbarrigsiz = self.getmargins("taskbar.backgroundright", "sizingmargins")
        #tbarrigcnt = self.getmargins("taskbar.backgroundright", "contentmargins")
        tbarrigbmp = self.getbitmap("taskbar.backgroundright")

        # assemble Tray data
        #  horizontal
        trayhorsiz = self.getmargins("traynotifyhoriz::traynotify.background", "sizingmargins")
        trayhorcnt = self.getmargins("traynotifyhoriz::traynotify.background", "contentmargins")
        trayhorbmp = self.getbitmap("traynotifyhoriz::traynotify.background")

        #  vertical
        trayversiz = self.getmargins("traynotifyvert::traynotify.background", "sizingmargins")
        trayvercnt = self.getmargins("traynotifyvert::traynotify.background", "contentmargins")
        trayverbmp = self.getbitmap("traynotifyvert::traynotify.background")

        #  colour palette
        tbarfg = self.getfg("taskbar::toolbar")
        trayfg = self.getfg("traynotify::clock")


        # Load the Taskbar texture
        taskbar = Image.open(self.tmpdir + "/BITMAP/" + tbarbtmbmp)
        taskbarw, taskbarh = taskbar.size # this will be used as the baseline texture height
        # FIXME: Taskbar height is at minimum 30px, but is managed by the contentmargins of the window list.
        # Don't forget to resize the Taskbar texture to match, therefore - minimum window list height's 22px.


        # Prepare the Start Button texture
        startbtn = Image.open(self.tmpdir + "/BITMAP/" + strtbtnbmp)
        w, h = startbtn.size
        h = h / strtbtnslices
        startbtn = startbtn.crop((0, 0, w, h))

        # Chop off the right sizing margin from the Start Button
        w = w - strtbtnsiz[1]
        startbtn = startbtn.crop((0, 0, w, h))

        # Calculate Start Button height against the panel's and make adjustments accordingly ahead of later calculations
        #strtfntheight = int(self.metrics["start::button"]["normal"]["font"].split(", ")[1]) # font size in pt
        strtfntheight = 20 # From STRING TABLE
        strtfntheight = max(20, math.ceil(strtfntheight * (96/72))) # 96 DPI

        h = strtbtncnt[2] + strtfntheight + strtbtncnt[3]
        startbtn = self.resizeimg(startbtn, h, strtbtnsiz[2], strtbtnsiz[3])

        # If the Start Button is taller than the Taskbar...
        if h > taskbarh:
            diff = h - taskbarh
            # Crop the texture to meet the expected size
            startbtn = startbtn.crop((0, 0, w, taskbarh))
            # Reduce the sizing margins
            newsiz = strtbtnsiz[3] - diff
            if newsiz < 0:
                newsiz = 0
            strtbtnsiz[3] = newsiz
            # Reduce the content margins too
            newcnt = strtbtncnt[3] - diff
            if newcnt < 0:
                newcnt = 0
            strtbtncnt[3] = newcnt
        elif h < taskbarh: # but if it is smaller...
            # Then make the Start Button as large as the Taskbar to properly match.
            startbtn = self.resizeimg(startbtn, taskbarh, strtbtnsiz[2], strtbtnsiz[3])
        h = taskbarh

        # Figure out the max top and bottom sizingmargins to split up the panel by
        topmargin = max(tbarbtmsiz[2], strtbtnsiz[2], trayhorsiz[2])
        btmmargin = max(tbarbtmsiz[3], strtbtnsiz[3], trayhorsiz[3])


        fade1 = 58
        fadeend1 = 144
        # Chop the Start Button into its pieces
        startleft = startbtn.crop((0, 0, strtbtnsiz[0], h))
        startcntr = startbtn.crop((strtbtnsiz[0], 0, w, h))
        startslic = startbtn.crop((w - 1, 0, w, h))

        # Add filler to the start button texture width if not wide enough
        if w < fade1:
            startcntr = self.extendimg(startcntr, startslic, fade1 - strtbtnsiz[0])
        elif w > fade1: # Shrink it if too wide
            startcntr = startcntr.resize((fade1 - strtbtnsiz[0], h), Image.NEAREST)
        w = fade1

        # Create the Start Button zone-texture
        startbtnimg = Image.new(mode="RGBA", size=(fadeend1, taskbarh))
        startbtnimg.paste(startleft, (0, 0))
        startbtnimg.paste(startcntr, (strtbtnsiz[0], 0))

        # Create the fade effect
        startslic = self.fade(startslic, -90, fadeend1 - fade1)

        # Paste the fade effect onto the texture
        startbtnimg.paste(startslic, (fade1, 0))


        # Prepare the Tray texture
        tray = Image.open(self.tmpdir + "/BITMAP/" + trayhorbmp)
        w, h = tray.size

        # Chop off the left sizing margin from the Tray
        tray = tray.crop((trayhorsiz[0], 0, w, h))
        w = w - trayhorsiz[0]

        # Ensure the tray's height matches the Taskbar's
        if h != taskbarh:
            tray = self.resizeimg(tray, taskbarh, trayhorsiz[2], trayhorsiz[3])
        h = taskbarh

        # FIXME: Reduce opacity if tray foreground != taskbar foreground


        fade2 = 98
        fadeend2 = 334
        # Chop the Tray into its pieces
        trayslic = tray.crop((0, 0, 1, h))
        traycntr = tray.crop((0, 0, w - trayhorsiz[1], h))
        trayrght = tray.crop((w - trayhorsiz[1], 0, w, h))

        # Add filler to the tray texture width if not wide enough
        if w < fade2:
            traycntr = self.extendimg(traycntr, trayslic, fade2 - trayhorsiz[1], True)
        elif w > fade2: # Shrink it if too wide
            traycntr = traycntr.resize((fade2 - trayhorsiz[1], h), Image.NEAREST)
        w = fade2

        # Create the Tray zone-texture
        trayimg = Image.new(mode="RGBA", size=(fadeend2, taskbarh))
        trayimg.paste(traycntr, (fadeend2 - fade2, 0))
        trayimg.paste(trayrght, (fadeend2 - trayhorsiz[1], 0))

        # Create the fade effect
        trayslic = self.fade(trayslic, 90, fadeend2 - fade2)

        # Paste the fade effect onto the texture
        trayimg.paste(trayslic, (0, 0))


        # Prepare the background layer
        panelbg = Image.new(mode="RGBA", size=(fadeend1 + taskbarw + fadeend2, taskbarh))

        leftslice = taskbar.crop((0, 0, 1, taskbarh))
        rightslice = taskbar.crop((taskbarw - 1, 0, taskbarw, taskbarh))
        leftslice = leftslice.resize((fadeend1, h), Image.NEAREST)
        rightslice = rightslice.resize((fadeend2, h), Image.NEAREST)

        panelbg.paste(leftslice, (0, 0))
        panelbg.paste(taskbar, (fadeend1, 0))
        panelbg.paste(rightslice, (fadeend1 + taskbarw, 0))

        # Then the 2nd layer
        paneltx = Image.new(mode="RGBA", size=(fadeend1 + taskbarw + fadeend2, taskbarh))

        paneltx.paste(startbtnimg, (0, 0))
        paneltx.paste(trayimg, (fadeend1 + taskbarw, 0))

        # Finally, merge them.
        panelbg = Image.alpha_composite(panelbg, paneltx)
        panelbg.save(self.tmpdir + "/%s.png" % filename, format="PNG")

        # Split the left side into top, center and bottom

        # Split the panel itself into top, center and bottom

        # Split the right side into top, center and bottom
