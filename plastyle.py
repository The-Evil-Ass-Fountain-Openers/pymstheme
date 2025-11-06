import os
import sys
from PIL import Image
import math
import shutil
import colorsys
import json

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
                factor = data[i, 0][3] / height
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


    def splitImage(self, image, margins):
        w, h = image.size
        # FIXME: Dies if sizes're 0.
        l = image.crop((0, margins[2], margins[0], h - margins[3]))
        c = image.crop((margins[0], margins[2], w - margins[1], h - margins[3]))
        r = image.crop((w - margins[1], margins[2], w, h - margins[3]))

        tl = image.crop((0, 0, margins[0], margins[2]))
        bl = image.crop((0, h - margins[3], margins[0], h))

        tc = image.crop((margins[0], 0, w - margins[1], margins[2]))
        bc = image.crop((margins[0], h - margins[3], w - margins[1], h))

        tr = image.crop((w - margins[1], 0, w, margins[2]))
        br = image.crop((w - margins[1], h - margins[3], w, h))

        print(w, h, margins, tl.size, l.size, bl.size, tc.size, c.size, bc.size, tr.size, r.size, br.size)
        return tl, l, bl, tc, c, bc, tr, r, br


    def imgToBase(self, path):
        pass #FIXME


    def rgbToPalette(self, rgb):
        result = []
        for i in rgb:
            result.append(str(i))
        return ",".join(result)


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

                if l > l2 and (l > 170 or l < 110):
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

                if l < l2 and (l > 170 or l < 110):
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
        taskbarw, taskbarh = taskbarbmp.size
        # Calculate intended Taskbar height based on which of the below is highest:
        #  Tray
        trayh = traycnt[2] + 16 + traycnt[3]
        #  Window List
        taskbarh = max(trayh, winlsheight)


        # Crop the Start Button if taller than the intended Taskbar height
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


        # Record the maximum top and bottom size margins to use later
        topmargin = max(taskbarsiz[2], strtbtnsiz[2], traysiz[2])
        btmmargin = max(taskbarsiz[3], strtbtnsiz[3], traysiz[3])


        # Change the texture height to a size that respects the maximum margins
        textureh = max(taskbarh, topmargin + 1 + btmmargin)
        # FIXME: regarding the margins, on a 31px panel 15, 15 does nothing, 15, 16 = 0, 0?, and 17, 15 nukes the texture entirely thus should produce an exception instead.

        # Resize the Taskbar and Tray textures to match
        taskbar = tools.changeheight(taskbarbmp, textureh, taskbarsiz[2], taskbarsiz[3])
        tray = tools.changeheight(traybmp, textureh, traysiz[2], traysiz[3])

        # Prepare the bottom layer (the Taskbar texture)
        taskbarw = fadeendl + taskbarw + fadeendr
        taskbar = tools.changewidth(taskbar, taskbarw, taskbarsiz[0], taskbarsiz[1])


        # Make the Start Button as tall as the texture to properly match.
        startbtn = tools.changeheight(startbtn, textureh, strtbtnsiz[2], strtbtnsiz[3])


        # Chop the Start Button into left, center and fade/extend-slice
        startleft = startbtn.crop((0, 0, strtbtnsiz[0], textureh))
        startcntr = startbtn.crop((strtbtnsiz[0], 0, w, textureh))
        startslic = startbtn.crop((w - 1, 0, w, textureh))

        # Extend the Start Button with filler if not wide enough
        if w < fadel:
            startcntr = self.extendimg(startcntr, startslic, fadel - strtbtnsiz[0])
        elif w > fadel: # Shrink it if too wide
            startcntr = startcntr.resize((fadel - strtbtnsiz[0], textureh), Image.NEAREST)
        w = fadel

        # Create the second layer and paste the Start Button texture
        taskbar2 = Image.new(mode="RGBA", size=(taskbarw, textureh))
        taskbar2.paste(startleft, (0, 0))
        taskbar2.paste(startcntr, (strtbtnsiz[0], 0))

        # Create the Start Button fade
        startslic = self.fade(startslic, False, fadeendl - fadel)

        # Paste it onto the layer
        taskbar2.paste(startslic, (fadel, 0))


        w, h = tray.size
        # Chop the Tray into right, center and fade/extend-slice
        trayslic = tray.crop((0, 0, 1, textureh))
        traycntr = tray.crop((0, 0, w - traysiz[1], textureh))
        trayrght = tray.crop((w - traysiz[1], 0, w, textureh))

        # Extend the System Tray with filler if not wide enough
        if w < fader:
            traycntr = self.extendimg(traycntr, trayslic, fader - traysiz[1], True)
        elif w > fader: # Shrink it if too wide
            traycntr = traycntr.resize((fader - traysiz[1], textureh), Image.NEAREST)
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


    def genPanelVert(self, strtbtnbmp, strtbtnsizold, strtbtncntold, taskbarbmp, taskbarsiz, traybmp, traysiz, traycnt, fadel, fadeendl, fader, fadeendr, tools):
        strtbtnsiz = [strtbtnsizold[0], strtbtnsizold[1], strtbtnsizold[2], strtbtnsizold[3]]
        strtbtncnt = [strtbtncntold[0], strtbtncntold[1], strtbtncntold[2], strtbtncntold[3]]
        taskbarw, taskbarh = taskbarbmp.size
        # Calculate intended Taskbar width:
        # Note: Width is actually freely resizable in XP without the Language Bar, but we'll go with an approx. of +3 tray icons wide - it has 2 minimum, thus we have 5 icons.
        #  Also, window list has 0 effect on the width.
        taskbarw = traycnt[0] + 80 + traycnt[1]


        # Record the maximum left and right size margins to use later
        lftmargin = max(taskbarsiz[0], strtbtnsiz[0], traysiz[0])
        rgtmargin = max(taskbarsiz[1], strtbtnsiz[1], traysiz[1])


        # Change the texture width to a size that respects the maximum margins
        texturew = max(taskbarw, lftmargin + 1 + rgtmargin)

        # Resize the Taskbar and Tray textures to match
        taskbar = tools.changewidth(taskbarbmp, texturew, taskbarsiz[0], taskbarsiz[1])
        tray = tools.changewidth(traybmp, texturew, traysiz[0], traysiz[1])

        # Prepare the bottom layer (the Taskbar texture)
        taskbarh = fadeendl + taskbarh + fadeendr
        taskbar = tools.changeheight(taskbar, taskbarh, taskbarsiz[2], taskbarsiz[3])


        # Prepare the Start Button for the fading
        w, h = strtbtnbmp.size
        startbtn = strtbtnbmp

        # Ensure the Start Button texture is as wide as the Taskbar is
        startbtn = tools.changewidth(startbtn, texturew, strtbtnsiz[0], strtbtnsiz[1])
        w = texturew


        h = h - strtbtnsiz[3]
        # Chop off the bottom of the Start Button texture
        startbtn = startbtn.crop((0, 0, w, h))
        # Reduce the content margins
        newcnt = strtbtncnt[3] - strtbtnsiz[3]
        if newcnt < 0:
            newcnt = 0
        strtbtncnt[3] = newcnt
        # Remove the bottom sizing margin
        strtbtnsiz[3] = 0

        # Resize the Start Button to the size of fadel
        startbtn = tools.changeheight(startbtn, fadel, strtbtnsiz[2], strtbtnsiz[3])
        h = fadel


        # Chop the Start Button into top, center and fade/extend-slice
        starttop = startbtn.crop((0, 0, texturew, strtbtnsiz[2]))
        startcntr = startbtn.crop((0, strtbtnsiz[2], texturew, fadel))
        startslic = startbtn.crop((0, h - 1, texturew, h))

        # Create the second layer and paste the Start Button texture
        taskbar2 = Image.new(mode="RGBA", size=(texturew, taskbarh))
        taskbar2.paste(starttop, (0, 0))
        taskbar2.paste(startcntr, (0, strtbtnsiz[2]))

        # Create the Start Button fade
        startslic = self.fadeVert(startslic, False, fadeendl - fadel)

        # Paste it onto the layer
        taskbar2.paste(startslic, (0, fadel))


        # Prepare the Start Button for the fading
        w, h = tray.size
        # Chop the System Tray into bottom, center and fade/extend-slice
        trayslic = tray.crop((0, 0, texturew, 1))
        traycntr = tray.crop((0, 0, texturew, h - traysiz[3]))
        traybtm = tray.crop((0, h - traysiz[3], texturew, h))

        # Extend the System Tray with filler if not tall enough
        if h < fader:
            traycntr = self.extendimgVert(traycntr, trayslic, fader - traysiz[3], True)
        elif h > fader: # Shrink it if too tall
            traycntr = traycntr.resize((texturew, fader - traysiz[3]), Image.NEAREST)
        h = fader

        # Paste the System Tray texture
        taskbar2.paste(traycntr, (0, taskbarh - fader))
        taskbar2.paste(traybtm, (0, taskbarh - traysiz[3]))

        trayslic = self.fadeVert(trayslic, True, fadeendr - fader)
        taskbar2.paste(trayslic, (0, taskbarh - fadeendr))


        # Generate the texture
        taskbar = Image.alpha_composite(taskbar, taskbar2)

        # Record the maximum top and bottom size margins
        topmargin = max(fadeendl, taskbarsiz[2])
        btmmargin = max(fadeendr, taskbarsiz[3])


        # Return the generated texture and the recorded margins
        return taskbar, [lftmargin, rgtmargin, topmargin, btmmargin], taskbarw


    def __init__(self, tmpdir):
        self.tmpdir = tmpdir

        os.mkdir(self.tmpdir + "/Taskbar")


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

        print(lighttheme, "rgb(" + str(strtmenuapps[0]) + "," + str(strtmenuapps[1]) + "," + str(strtmenuapps[2]) + ")", \
            "rgb(" + str(strtmenuappsfg[0]) + "," + str(strtmenuappsfg[1]) + "," + str(strtmenuappsfg[2]) + ")", \
            "rgb(" + str(strtmenuplcs[0]) + "," + str(strtmenuplcs[1]) + "," + str(strtmenuplcs[2]) + ")", \
            "rgb(" + str(strtmenuplcsfg[0]) + "," + str(strtmenuplcsfg[1]) + "," + str(strtmenuplcsfg[2]) + ")", \
            "rgb(" + str(widgetbg[0]) + "," + str(widgetbg[1]) + "," + str(widgetbg[2]) + ")")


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


        fadel = 36
        fadeendl = 122
        fader = 80
        fadeendr = 316
        # Generate bottom Taskbar texture
        tbarbtm, tbarbtmsiz, tbarbtmheight = self.genPanel(startbtn, strtbtnsiz, strtbtncnt, tbarbtm, tbarbtmsiz, winlheight, trayhor, trayhorsiz, trayhorcnt, fadel, fadeendl, fader, fadeendr, tools)


        # Get the remaining data of the top Taskbar
        tbartop = tools.getbitmap("taskbar.backgroundtop")
        tbartopsiz = tools.getmargins("taskbar.backgroundtop", "sizingmargins")
        #tbartopcnt = tools.getmargins("taskbar.backgroundtop", "contentmargins")

        tbartop = Image.open(self.tmpdir + "/BITMAP/" + tbartop)

        # Repeat with the top Taskbar
        tbartop, tbartopsiz, tbartopheight = self.genPanel(startbtn, strtbtnsiz, strtbtncnt, tbartop, tbartopsiz, winlheight, trayhor, trayhorsiz, trayhorcnt, fadel, fadeendl, fader, fadeendr, tools)


        # Get the data of the left Taskbar
        tbarleft = tools.getbitmap("taskbar.backgroundleft")
        tbarleftsiz = tools.getmargins("taskbar.backgroundleft", "sizingmargins")
        #tbarleftcnt = tools.getmargins("taskbar.backgroundleft", "contentmargins")

        tbarleft = Image.open(self.tmpdir + "/BITMAP/" + tbarleft)


        fadel = 58
        fadeendl = 144
        fader = 98
        fadeendr = 334
        # Generate left Taskbar texture
        tbarleft, tbarleftsiz, tbarleftheight = self.genPanelVert(startbtn, strtbtnsiz, strtbtncnt, tbarleft, tbarleftsiz, trayver, trayversiz, trayvercnt, fadel, fadeendl, fader, fadeendr, tools)


        # Get the data of the right Taskbar
        tbarright = tools.getbitmap("taskbar.backgroundright")
        tbarrightsiz = tools.getmargins("taskbar.backgroundright", "sizingmargins")
        #tbarrightcnt = tools.getmargins("taskbar.backgroundright", "contentmargins")

        tbarright = Image.open(self.tmpdir + "/BITMAP/" + tbarright)

        # Repeat with the right Taskbar
        tbarright, tbarrightsiz, tbarrightheight = self.genPanelVert(startbtn, strtbtnsiz, strtbtncnt, tbarright, tbarrightsiz, trayver, trayversiz, trayvercnt, fadel, fadeendl, fader, fadeendr, tools)


        # Generate Plasma Style folder
        os.mkdir(self.tmpdir + "/plasma")
        with open(os.path.expanduser(self.tmpdir + "/plasma/metadata.json"), "w") as fp:
            result = {
                "KPlugin": {
                    "Authors": [
                        {
                            "Name": "Microsoft Corporation"
                        }
                    ],
                    "Category": "",
                    "Description": "tbd",
                    "EnabledByDefault": True,
                    "Id": filename,
                    "Name": name
                },
                "X-Plasma-API": "5.0"
            }
            fp.write(json.dumps(result, indent=4))

        # Create the colour scheme for the desktoptheme
        with open(os.path.expanduser(self.tmpdir + "/plasma/colors"), "w") as fp:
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
            result.append("ForegroundInactive=175,176,179")
            result.append("ForegroundLink=61,174,230")
            result.append("ForegroundNegative=231,76,60")
            result.append("ForegroundNeutral=253,188,75")
            result.append("ForegroundNormal=239,240,241")
            result.append("ForegroundPositive=46,204,113")
            result.append("ForegroundVisited=61,174,230")
            result.append("")
            result.append("[Colors:Header]")
            result.append("BackgroundAlternate=" + palette["activecaption"])
            result.append("BackgroundNormal" + palette["activecaption"])
            result.append("ForegroundInactive=" + palette["inactivecaptiontext"])
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.rgbToPalette(headerfg))
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Header][Inactive]")
            result.append("BackgroundAlternate=" + palette["inactivecaption"])
            result.append("BackgroundNormal" + palette["inactivecaption"])
            result.append("ForegroundInactive=" + palette["inactivecaptiontext"])
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.rgbToPalette(headerfg))
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Selection]")
            result.append("BackgroundAlternate=" + palette["highlight"])
            result.append("BackgroundNormal=" + palette["highlight"])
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
            result.append("ForegroundInactive=" + palette["highlight"]) # todo - 140?
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + palette["windowtext"])
            result.append("ForegroundPositive=39,174,96")
            result.append("ForegroundVisited=128,0,128")
            result.append("")
            result.append("[Colors:Window]")
            result.append("BackgroundAlternate=" + palette["btnface"])
            result.append("BackgroundNormal=" + self.rgbToPalette(widgetbg))
            result.append("ForegroundInactive=" + palette["highlight"]) # todo - 140?
            result.append("ForegroundLink=0,0,255")
            result.append("ForegroundNegative=218,68,83")
            result.append("ForegroundNeutral=246,116,0")
            result.append("ForegroundNormal=" + self.rgbToPalette(panelfg))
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


        # # Convert panels to SVG
        # panelsvg =
        # self.convertToSVG(
        #
        #
        # Split each Taskbar into their pieces
        taskbarbtmtl, taskbarbtml, taskbarbtmbl, taskbarbtmtc, taskbarbtmc, taskbarbtmbc, taskbarbtmtr, taskbarbtmr, taskbarbtmbr = self.splitImage(tbarbtm, tbarbtmsiz)
        taskbartoptl, taskbartopl, taskbartopbl, taskbartoptc, taskbartopc, taskbartopbc, taskbartoptr, taskbartopr, taskbartopbr = self.splitImage(tbartop, tbartopsiz)
        taskbarlefttl, taskbarleftl, taskbarleftbl, taskbarlefttc, taskbarleftc, taskbarleftbc, taskbarlefttr, taskbarleftr, taskbarleftbr = self.splitImage(tbarleft, tbarleftsiz)
        taskbarrighttl, taskbarrightl, taskbarrightbl, taskbarrighttc, taskbarrightc, taskbarrightbc, taskbarrighttr, taskbarrightr, taskbarrightbr = self.splitImage(tbarright, tbarrightsiz)


        # Save each piece as an image
        taskbarbtmtl.save(self.tmpdir + "/Taskbar/%s bottomtl.png" % filename, format="PNG")
        taskbarbtml.save(self.tmpdir + "/Taskbar/%s bottoml.png" % filename, format="PNG")
        taskbarbtmbl.save(self.tmpdir + "/Taskbar/%s bottombl.png" % filename, format="PNG")
        taskbarbtmtc.save(self.tmpdir + "/Taskbar/%s bottomtc.png" % filename, format="PNG")
        taskbarbtmc.save(self.tmpdir + "/Taskbar/%s bottomc.png" % filename, format="PNG")
        taskbarbtmbc.save(self.tmpdir + "/Taskbar/%s bottombc.png" % filename, format="PNG")
        taskbarbtmtr.save(self.tmpdir + "/Taskbar/%s bottomtr.png" % filename, format="PNG")
        taskbarbtmr.save(self.tmpdir + "/Taskbar/%s bottomr.png" % filename, format="PNG")
        taskbarbtmbr.save(self.tmpdir + "/Taskbar/%s bottombr.png" % filename, format="PNG")

        taskbartoptl.save(self.tmpdir + "/Taskbar/%s toptl.png" % filename, format="PNG")
        taskbartopl.save(self.tmpdir + "/Taskbar/%s topl.png" % filename, format="PNG")
        taskbartopbl.save(self.tmpdir + "/Taskbar/%s topbl.png" % filename, format="PNG")
        taskbartoptc.save(self.tmpdir + "/Taskbar/%s toptc.png" % filename, format="PNG")
        taskbartopc.save(self.tmpdir + "/Taskbar/%s topc.png" % filename, format="PNG")
        taskbartopbc.save(self.tmpdir + "/Taskbar/%s topbc.png" % filename, format="PNG")
        taskbartoptr.save(self.tmpdir + "/Taskbar/%s toptr.png" % filename, format="PNG")
        taskbartopr.save(self.tmpdir + "/Taskbar/%s topr.png" % filename, format="PNG")
        taskbartopbr.save(self.tmpdir + "/Taskbar/%s topbr.png" % filename, format="PNG")

        taskbarlefttl.save(self.tmpdir + "/Taskbar/%s lefttl.png" % filename, format="PNG")
        taskbarleftl.save(self.tmpdir + "/Taskbar/%s leftl.png" % filename, format="PNG")
        taskbarleftbl.save(self.tmpdir + "/Taskbar/%s leftbl.png" % filename, format="PNG")
        taskbarlefttc.save(self.tmpdir + "/Taskbar/%s lefttc.png" % filename, format="PNG")
        taskbarleftc.save(self.tmpdir + "/Taskbar/%s leftc.png" % filename, format="PNG")
        taskbarleftbc.save(self.tmpdir + "/Taskbar/%s leftbc.png" % filename, format="PNG")
        taskbarlefttr.save(self.tmpdir + "/Taskbar/%s lefttr.png" % filename, format="PNG")
        taskbarleftr.save(self.tmpdir + "/Taskbar/%s leftr.png" % filename, format="PNG")
        taskbarleftbr.save(self.tmpdir + "/Taskbar/%s leftbr.png" % filename, format="PNG")

        taskbarrighttl.save(self.tmpdir + "/Taskbar/%s righttl.png" % filename, format="PNG")
        taskbarrightl.save(self.tmpdir + "/Taskbar/%s rightl.png" % filename, format="PNG")
        taskbarrightbl.save(self.tmpdir + "/Taskbar/%s rightbl.png" % filename, format="PNG")
        taskbarrighttc.save(self.tmpdir + "/Taskbar/%s righttc.png" % filename, format="PNG")
        taskbarrightc.save(self.tmpdir + "/Taskbar/%s rightc.png" % filename, format="PNG")
        taskbarrightbc.save(self.tmpdir + "/Taskbar/%s rightbc.png" % filename, format="PNG")
        taskbarrighttr.save(self.tmpdir + "/Taskbar/%s righttr.png" % filename, format="PNG")
        taskbarrightr.save(self.tmpdir + "/Taskbar/%s rightr.png" % filename, format="PNG")
        taskbarrightbr.save(self.tmpdir + "/Taskbar/%s rightbr.png" % filename, format="PNG")

        if os.path.exists(os.path.expanduser("~/.local/share/plasma/desktoptheme/" + filename)):
            shutil.rmtree(os.path.expanduser("~/.local/share/plasma/desktoptheme/" + filename))
        shutil.move(self.tmpdir + "/plasma", os.path.expanduser("~/.local/share/plasma/desktoptheme/" + filename))

        # Save the Bottom Taskbar as a PNG for Global Theme's preview
        return tbarbtm, tbarbtmheight
