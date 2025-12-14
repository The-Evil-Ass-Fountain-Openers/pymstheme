from new.data import data
from new.colors import colors
from new.aurorae import aurorae
import os, sys, tempfile

filename = os.path.splitext(os.path.basename(sys.argv[1]))[0]
tmpdir = tempfile.mkdtemp()

data = data(tmpdir, sys.argv[1], filename)
data.load()

print(data.name)
print(data.colors)
print(data.sizes)
print(data.inis)

for i, colid in enumerate(data.colors):
    # FIXME: Excluding colour schemes and Plasma Styles, do everything with the size variants?
    # for size in range(0, len(data.sizes)):
    size = 0
    num = (i * len(data.sizes)) + size
    print(num, len(data.inis), data.inis.keys())

    res = list(data.inis.keys())[num]
    sizid = list(data.sizes.keys())[size]

    # Load the variant and patch in STRING TABLE substitutions, ready for its conversion
    rsdta = data.loadvar(res)

    # Assemble the names for this colour scheme
    name = "%s: %s" % (data.name, data.colors[colid])
    if size == 0:
        fullname = name # Don't state the font size on the default
    else:
        fullname = "%s: %s (%s)" % (data.name, data.colors[colid], data.sizes[sizid])
    intname = filename + colid.capitalize()
    intname = intname.replace(" ", "")
    if size == 0:
        intfullname = intname
    else:
        intfullname = filename + colid.capitalize() + sizid.capitalize()
        intfullname = intfullname.replace(" ", "")
    print(name)
    print(fullname)
    print(intname)
    print(intfullname)

    if size == 0:
        # Generate the colour scheme
        color = colors(tmpdir, rsdta)
        color.generate(intname, name)

        # Generate the Plasma Style
        # plasma = desktoptheme(tmpdir, rsdta)
        # plasma.generate(intname, name)

    # Generate the Aurorae QML
    tbar = aurorae(tmpdir, rsdta)
    tbar.generate(intname, name)

    # Generate the Global Theme

    # Generate a Libadwaita/GTK/Granite stylesheet

    if size == 0:
        color.install()

    tbar.install()
    # FIXME: In WTPC, provide the option to pick the option to select and/one of the font sizes, and specify the names on its side.
