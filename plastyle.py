import os
import sys
from PIL import Image
import math
import shutil
import colorsys


class pstyl:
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

    def extendimgVert(self, image, slic, maxheight, backwards=False):
        if not backwards:
            w, h = image.size
            gap = maxheight - h

            result = Image.new(mode="RGBA", size=(w, maxheight))
            result.paste(image, (0, 0))

            dupe = slic.resize((w, gap), Image.NEAREST)
            result.paste(dupe, (0, h))
            return result
        else:
            w, h = image.size
            gap = maxheight - h

            result = Image.new(mode="RGBA", size=(w, maxheight))
            dupe = slic.resize((w, gap), Image.NEAREST)
            result.paste(dupe, (0, 0))

            result.paste(image, (0, gap))
            return result


    def fade(self, slic, backwards, width):
        # chop slice into each pixel, get its transparency, then make a fade gradient whose max opacity matches, before stitching them back together
        strips = []
        data = slic.convert("RGBA").load()
        w, h = slic.size
        i = 0
        while i < h:
            strip = slic.crop((0, i, 1, i + 1))
            strip = strip.resize((width, 1), Image.NEAREST)

            if data[0, i][3] != 0: # Save time and skip colourlessness
                factor = data[0, i][3] / width
                if backwards:
                    begin = 0
                else:
                    begin = data[0, i][3]
                    factor = factor * -1
                fade = Image.new('L', (width, 1))
                for x in range(width):
                    begin += factor
                    if begin < 0:
                        begin = 0
                    fade.putpixel((x, 0), round(begin))

                strip.putalpha(fade)
            strips.append(strip)
            i+=1
        result = Image.new(mode="RGBA", size=(width, h))
        for i in range(0, h):
            result.paste(strips[i], (0, i))
        return result

    def fadeVert(self, slic, backwards, height):
        strips = []
        data = slic.convert("RGBA").load()
        w, h = slic.size
        i = 0
        while i < w:
            strip = slic.crop((i, 0, i + 1, 1))
            strip = strip.resize((1, height), Image.NEAREST)

            if data[i, 0][3] != 0: # Save time and skip colourlessness
                factor = data[i, 0][3] / width
                if backwards:
                    begin = 0
                else:
                    begin = data[i, 0][3]
                    factor = factor * -1
                fade = Image.new('L', (1, height))
                for y in range(height):
                    begin += factor
                    if begin < 0:
                        begin = 0
                    fade.putpixel((0, y), round(begin))

                strip.putalpha(fade)
            strips.append(strip)
            i+=1
        result = Image.new(mode="RGBA", size=(w, height))
        for i in range(0, w):
            result.paste(strips[i], (i, 0))
        return result


    def imgToBase(self, path):
        pass #FIXME


    def isFgContrast(self, clr1, clr2):

        h, l, s = colorsys.rgb_to_hls(clr1[0], clr1[1], clr1[2])
        h, l2, s = colorsys.rgb_to_hls(clr2[0], clr2[1], clr2[2])

        if l > l2:
            return (l - l2) > 0.5
        else:
            return (l2 - l) > 0.5


    def colourIsLight(self, rgb):
        # True: Light
        # False: Dark
        lumi = .2126 * rgb[0] + .7152 * rgb[1] + .0722 * rgb[2]

        if lumi > 102:
            return True
        else:
            return False


    def BMPColor(self, idn, sizmargins):
        # Chop off the sizing margins before getting colouring
        bmp = Image.open(self.tmpdir + "/BITMAP/" + idn)
        w, h = bmp.size
        bmp = bmp.crop((sizmargins[0], sizmargins[2], w - sizmargins[1], h - sizmargins[3]))

        # Now get the colour and return it
        bmp.resize((1, 1))
        bmp = bmp.convert("RGBA").load()
        return [bmp[0, 0][0], bmp[0, 0][1], bmp[0, 0][2]]

    def plasmoidColor(self, lighttheme, apps, appsfg, plcs, plcsfg, classictbar, classictbarfg):
        if lighttheme:
            if not self.colourIsLight(appsfg):
                # Start Menu applications list
                return apps
            elif not self.colourIsLight(plcsfg):
                # Start Menu places sidebar
                return plcs
            elif not self.colourIsLight(classictbarfg):
                # Windows Classic active titlebar colour
                return classictbar
            else:
                # Invert the least dark of the 2 dark colours
                #  Note: if too grey, invert the darker colour anyway
                h, l, s = colorsys.rgb_to_hls(apps[0], apps[1], apps[2])
                h2, l2, s2 = colorsys.rgb_to_hls(plcs[0], plcs[1], plcs[2])

                if l > l2 and l > 170 and l < 110:
                    l = 255 - l
                    r, g, b = colorsys.hls_to_rgb(h, l, s)
                    r, g, b = round(r), round(g), round(b) #Convert back to integers
                    return [r, g, b]
                else:
                    l2 = 255 - l2
                    r, g, b = colorsys.hls_to_rgb(h2, l2, s2)
                    r, g, b = round(r), round(g), round(b)
                    return [r, g, b]
        else:
            if self.colourIsLight(appsfg):
                # Start Menu applications list
                return apps
            elif self.colourIsLight(plcsfg):
                # Start Menu places sidebar
                return plcs
            elif self.colourIsLight(classictbarfg):
                # Windows Classic active titlebar colour
                return classictbar
            else:
                # Invert the least bright of the 2 bright colours
                #  Note: if too grey, invert the lighter colour anyway
                h, l, s = colorsys.rgb_to_hls(apps[0], apps[1], apps[2])
                h2, l2, s2 = colorsys.rgb_to_hls(plcs[0], plcs[1], plcs[2])

                if l < l2 and l > 170 and l < 110:
                    l = 255 - l
                    r, g, b = colorsys.hls_to_rgb(h, l, s)
                    r, g, b = round(r), round(g), round(b)
                    return [r, g, b]
                else:
                    l2 = 255 - l2
                    r, g, b = colorsys.hls_to_rgb(h2, l2, s2)
                    r, g, b = round(r), round(g), round(b)
                    return [r, g, b]



    def genPanel(self, strtbtnbmp, strtbtnsizold, strtbtncntold, taskbarbmp, taskbarsiz, winlsheight, traybmp, traysiz, traycnt, fadel, fadeendl, fader, fadeendr, tools):
        w, taskbarh = taskbarbmp.size
        # Calculate intended Taskbar height based on which of the below is highest:
        #  Tray
        trayh = traycnt[2] + 16 + traycnt[3]
        #  Window List
        taskbarh = max(trayh, winlsheight)

        # Resize the Taskbar and Tray textures to match
        taskbar = tools.changeheight(taskbarbmp, taskbarh, taskbarsiz[2], taskbarsiz[3])
        tray = tools.changeheight(traybmp, taskbarh, traysiz[2], traysiz[3])

        # Prepare the bottom layer (the Taskbar texture)
        taskbarw = fadeendl + w + fadeendr
        taskbar = tools.changewidth(taskbar, taskbarw, taskbarsiz[0], taskbarsiz[1])


        # Prepare the Start Button for the fading
        w, h = strtbtnbmp.size
        startbtn = strtbtnbmp
        strtbtnsiz = [strtbtnsizold[0], strtbtnsizold[1], strtbtnsizold[2], strtbtnsizold[3]]
        strtbtncnt = [strtbtncntold[0], strtbtncntold[1], strtbtncntold[2], strtbtncntold[3]]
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
            startbtn = tools.changeheight(startbtn, taskbarh, strtbtnsiz[2], strtbtnsiz[3])


        # Record the maximum top and bottom size margins to use later
        topmargin = max(taskbarsiz[2], strtbtnsiz[2], traysiz[2])
        btmmargin = max(taskbarsiz[3], strtbtnsiz[3], traysiz[3])


        # Chop the Start Button into left, center and fade/extend-slice
        startleft = startbtn.crop((0, 0, strtbtnsiz[0], taskbarh))
        startcntr = startbtn.crop((strtbtnsiz[0], 0, w, taskbarh))
        startslic = startbtn.crop((w - 1, 0, w, taskbarh))

        # Extend the Start Button with filler if not wide enough
        if w < fadel:
            startcntr = self.extendimg(startcntr, startslic, fadel - strtbtnsiz[0])
        elif w > fadel: # Shrink it if too wide
            startcntr = startcntr.resize((fadel - strtbtnsiz[0], taskbarh), Image.NEAREST)
        w = fadel

        # Create the second layer and paste the Start Button texture
        taskbar2 = Image.new(mode="RGBA", size=(taskbarw, taskbarh))
        taskbar2.paste(startleft, (0, 0))
        taskbar2.paste(startcntr, (strtbtnsiz[0], 0))

        # Create the Start Button fade
        startslic = self.fade(startslic, False, fadeendl - fadel)

        # Paste it onto the layer
        taskbar2.paste(startslic, (fadel, 0))


        w, h = tray.size
        # Chop the Tray into right, center and fade/extend-slice
        trayslic = tray.crop((0, 0, 1, taskbarh))
        traycntr = tray.crop((0, 0, w - traysiz[1], taskbarh))
        trayrght = tray.crop((w - traysiz[1], 0, w, taskbarh))

        # Extend the System Tray with filler if not wide enough
        if w < fader:
            traycntr = self.extendimg(traycntr, trayslic, fader - traysiz[1], True)
        elif w > fader: # Shrink it if too wide
            traycntr = traycntr.resize((fader - traysiz[1], taskbarh), Image.NEAREST)
        w = fader

        # Paste the System Tray texture
        taskbar2.paste(trayrght, (taskbarw - traysiz[1], 0))
        taskbar2.paste(traycntr, (taskbarw - fader, 0))

        trayslic = self.fade(trayslic, True, fadeendr - fader)
        taskbar2.paste(trayslic, (taskbarw - fadeendr, 0))


        # Generate the texture
        taskbar = Image.alpha_composite(taskbar, taskbar2)

        # Record the maximum left and right size margins
        lftmargin = max(fadeendl, taskbarsiz[0])
        rgtmargin = max(fadeendr, taskbarsiz[1])


        # Return the generated texture and the recorded margins
        return taskbar, [lftmargin, rgtmargin, topmargin, btmmargin], taskbarh




    def __init__(self, tmpdir):
        self.tmpdir = tmpdir

    def generate(self, metrics, name, filename, palette, tools):
        # Note: L R T B, image/sizing margins = margin for texture's edge, content margins = margins surrounding the thing's children

        trantray = False
        # Assemble the colour palette
        #  Panel
        panelfg = tools.getsplitfg("taskbar::toolbar")
        trantray = self.isFgContrast(panelfg, tools.getsplitfg("traynotify::clock"))
        # FIXME: add fill hint usage for the textured portions of the colour palette?
        #  Header
        headerfg = tools.getsplitfg("startpanel.userpane")

        #  Textboxes
        # FIXME: Textbox is called Edit.

        #  Buttons

        #  Selection

        #  View

        #  Window Manager

        #  Widget Background
        lighttheme = not self.colourIsLight(panelfg)
        strtmenuapps = tools.getbitmap("startpanel.proglist")
        strtmenuapps = self.BMPColor(strtmenuapps, tools.getmargins("startpanel.proglist", "sizingmargins"))
        strtmenuappsfg = tools.getsplitfg("startpanel.proglist")
        strtmenuplcs = tools.getbitmap("startpanel.placeslist")
        strtmenuplcs = self.BMPColor(strtmenuplcs, tools.getmargins("startpanel.placeslist", "sizingmargins"))
        strtmenuplcsfg = tools.getsplitfg("startpanel.placeslist")
        widgetbg = self.plasmoidColor(lighttheme, strtmenuapps, strtmenuappsfg, strtmenuplcs, strtmenuplcsfg, tools.palettergb(palette["activecaption"]), tools.palettergb(palette["captiontext"]))


        # Get the Start Button texture and its metrics
        # Note: There is only 1 Start Button texture regardless of orientation
        startbtn = tools.getbitmap("start::button")
        strtbtnsiz = tools.getmargins("start::button", "sizingmargins")
        strtbtncnt = tools.getmargins("start::button", "contentmargins")
        slices = int(metrics["start::button"]["normal"]["imagecount"])
        # FIXME: check imagelayout (horizontal or vertical)

        # Chop the other states out
        startbtn = Image.open(self.tmpdir + "/BITMAP/" + startbtn)
        w, h = startbtn.size
        h = h / slices
        startbtn = startbtn.crop((0, 0, w, h))

        # Chop the end of the Start Button off
        w = w - strtbtnsiz[1]
        strtbtnsiz[1] = 0
        startbtn = startbtn.crop((0, 0, w, h))

        # Calculate intended Start Button height and resize to match
        #strtfntheight = int(self.metrics["start::button"]["normal"]["font"].split(", ")[1]) # font size in pt
        strtfntheight = 20 # From STRING TABLE
        strtfntheight = math.ceil(strtfntheight * (96/72)) # 96 DPI

        h = strtbtncnt[2] + strtfntheight + strtbtncnt[3]
        startbtn = tools.changeheight(startbtn, h, strtbtnsiz[2], strtbtnsiz[3])


        # Get the data of the horizontal and vertical trays
        trayhor = tools.getbitmap("traynotifyhoriz::traynotify.background")
        trayhorsiz = tools.getmargins("traynotifyhoriz::traynotify.background", "sizingmargins")
        trayhorcnt = tools.getmargins("traynotifyhoriz::traynotify.background", "contentmargins")

        trayver = tools.getbitmap("traynotifyvert::traynotify.background")
        trayversiz = tools.getmargins("traynotifyvert::traynotify.background", "sizingmargins")
        trayvercnt = tools.getmargins("traynotifyvert::traynotify.background", "contentmargins")

        trayhor = Image.open(self.tmpdir + "/BITMAP/" + trayhor)
        trayver = Image.open(self.tmpdir + "/BITMAP/" + trayver)

        # Chop the end of the System Trays off
        w, h = trayhor.size
        trayhor = trayhor.crop((trayhorsiz[0], 0, w, h))
        trayhorsiz[0] = 0

        w, h = trayver.size
        trayver = trayver.crop((0, trayversiz[2], w, h))
        trayversiz[2] = 0


        # If the tray's foreground contrasts the Taskbar's, reduce the tray's opacity to compensate
        if trantray:
            trayhor = trayhor.convert("RGBA")
            trayhor = trayhor.convert("RGBA")
            trayhor.putalpha(128)
            trayver.putalpha(128)


        # Get the remaining data of the bottom Taskbar
        tbarbtm = tools.getbitmap("taskbar.backgroundbottom")
        tbarbtmsiz = tools.getmargins("taskbar.backgroundbottom", "sizingmargins")
        #tbarbtmcnt = tools.getmargins("taskbar.backgroundbottom", "contentmargins")

        tbarbtm = Image.open(self.tmpdir + "/BITMAP/" + tbarbtm)

        winlhor = tools.getbitmap("taskband::toolbar.button")
        winlhorsiz = tools.getmargins("taskband::toolbar.button", "sizingmargins")
        winlhorcnt = tools.getmargins("taskband::toolbar.button", "contentmargins")
        # Get the height
        #winlheight = int(self.metrics["taskband::toolbar"]["normal"]["font"].split(", ")[1]) # font size in pt
        winlheight = 9 # From STRING TABLE
        winlheight = math.ceil(winlheight * (96/72))
        winlheight = winlhorcnt[2] + winlheight + winlhorcnt[3]
        if (winlhorcnt[2] + 22 + winlhorcnt[3]) > winlheight:
            # Note: For some reason, in measurements it is 22px instead of 16px, idk why but I'm just going with it:
            winlheight = winlhorcnt[2] + 22 + winlhorcnt[3]


        fadel = 58
        fadeendl = 144
        fader = 98
        fadeendr = 334
        # Generate bottom Taskbar texture
        tbarbtm, tbarbtmsiz, tbarbtmheight = self.genPanel(startbtn, strtbtnsiz, strtbtncnt, tbarbtm, tbarbtmsiz, winlheight, trayhor, trayhorsiz, trayhorcnt, fadel, fadeendl, fader, fadeendr, tools)

        # FIXME save the bottom texture
        tbarbtm.save(self.tmpdir + "/%s bottom.png" % filename, format="PNG")

        # Split the Taskbar into top-left, left, bottom-left, top-center, center, bottom-center, top-right, right, bottom-right and save all
        #FIXME


        # Get the remaining data of the top Taskbar
        tbartop = tools.getbitmap("taskbar.backgroundtop")
        tbartopsiz = tools.getmargins("taskbar.backgroundtop", "sizingmargins")
        #tbartopcnt = tools.getmargins("taskbar.backgroundtop", "contentmargins")

        tbartop = Image.open(self.tmpdir + "/BITMAP/" + tbartop)

        # Repeat with the top Taskbar
        tbartop, tbartopsiz, tbartopheight = self.genPanel(startbtn, strtbtnsiz, strtbtncnt, tbartop, tbartopsiz, winlheight, trayhor, trayhorsiz, trayhorcnt, fadel, fadeendl, fader, fadeendr, tools)

        # FIXME save the top texture
        tbartop.save(self.tmpdir + "/%s top.png" % filename, format="PNG")







