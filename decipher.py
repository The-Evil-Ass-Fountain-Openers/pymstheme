#!/usr/bin/python3
import sys
import os
import tempfile
import subprocess
import clrscheme, plastyle, laf, tools
filename = sys.argv[1]
tmpdir = tempfile.mkdtemp()
if "/" in filename:
    filename = filename.split("/")[-1]


def sht(strin):
    if ";" in strin:
        # Remove comments
        strin = strin.split(";")[0]
    # Remove spaces
    while len(strin) >= 1 and strin[-1] == " ":
        strin = strin[:-1]
    # Remove prefix spaces
    while len(strin) >= 1 and strin[0] == " ":
        strin = strin[1:]

    return strin

def decode(path):
    with open(path, "rb") as fp:
        data = fp.read().hex(' ').split(' ')
    if data[0] == "ff" and data[1] == "fe" and not (data[2] == "00" and data[3] == "00"):
        print("Debug: Detected utf-16le in this variant...")
        fp = bytes.fromhex("".join(data)).decode('utf-16-le')
    else:
        data = list(filter(lambda x: x!="00", data))
        fp = bytes.fromhex("".join(data)).decode('windows-1255')
    return fp


def parseini(path):
    idn = ""
    val = ""
    # The file comes with plenty of 0s we need to take out in hex, otherwise the file can't be read as text by python properly.
    fp = decode(path)

    data = {}
    current = None
    for line in fp.splitlines():
        line = line.rstrip()

        if line.startswith(";"): # Whistler's syntax uses ; as comments
            continue
        elif line.startswith(" "): # AFAIK this is invalid syntax?
            continue
        elif line.startswith("["): # Group init
            current = line[1:line.index("]")].lower()
            subval = "normal"
            if "(" in current and ")" in current:
                subval = current[current.index("(")+1:current.index(")")]
                current = current[0:current.index("(")]

            if not current in data:
                data[current] = {}
            if subval not in data[current]:
                data[current][subval] = {}
        elif not current:
            continue # There shouldn't be groupless settings!
        elif "=" in line:
            idn, val = line.split("=")
            idn = sht(idn).lower()
            val = sht(val)
            if val.upper().endswith(".BMP"):
                val = val.upper().replace("\\", "_").replace(".", "_")

            data[current][subval][idn] = val

    return data


def info(colors, sizes, path):
    idn = ""
    val = ""
    # The file comes with plenty of 0s we need to take out in hex, otherwise the file can't be read as text by python properly.
    fp = decode(path)

    stylenm = None
    clrschm = {}
    fntsize = {}
    inis = {}

    current = None
    name = None

    for line in fp.splitlines():
        line = line.rstrip()
        if line.startswith(";"):
            continue
        elif line.startswith(" "):
            continue
        elif line.startswith("["):
            current = line[1:line.index("]")]

            # Note ID for its lines to use
            if current.lower().startswith("colorscheme."):
                name = current[12:]
            elif current.lower().startswith("size."):
                name = current[5:]
        elif not current:
            continue
        elif "=" in line:
            idn, val = line.split("=")
            idn = sht(idn).lower()
            val = sht(val)

            # Store necessary information in the respective dicts
            if current.lower() == "documentation" and idn.lower() == "displayname":
                stylenm = val
            elif current.lower().startswith("colorscheme.") and idn.lower() == "displayname":
                if name in colors:
                    colors[name] = val
                else:
                    print("DEBUG: Ignoring %s which isn't in COLORNAMES" % name)
            elif current.lower().startswith("size.") and idn.lower() == "displayname":
                if name in sizes:
                    sizes[name] = val
                else:
                    print("DEBUG: Ignoring %s which isn't in SIZENAMES" % name)

    return stylenm, colors, sizes


def hex0list(path):
    result = {}
    with open(path, "rb") as fp:
        hexa = fp.read().hex(' ').split(' ')

    first = 0
    i = 0
    while i < len(hexa):
        if hexa[i] == "00" and hexa[i+1] == "00":
            # we found the terminator and have a non-empty string
            if (i - first) > 2:
                val = ""
                for ii in range(first, i):
                    if hexa[ii] != "00":
                        val = val + hexa[ii]
                result[bytes.fromhex(val).decode('windows-1255')] = None
            first = i + 2
        i += 2 # there are 00s inbetween that we want to skip

    return result


# Extract COLORNAMES and SIZENAMES from the msstyles
p = subprocess.Popen(['wrestool', '--extract', '--type', "COLORNAMES", '--name', "1", '--raw', '--output', tmpdir + "/COLORNAMES", sys.argv[1]])
p.communicate()
p = subprocess.Popen(['wrestool', '--extract', '--type', "SIZENAMES", '--name', "1", '--raw', '--output', tmpdir + "/SIZENAMES", sys.argv[1]])
p.communicate()

# Extract FILERESNAMES from the msstyles
p = subprocess.Popen(['wrestool', '--extract', '--type', "FILERESNAMES", '--name', "1", '--raw', '--output', tmpdir + "/FILERESNAMES", sys.argv[1]])
p.communicate()

# Collate IDs
colors = hex0list(tmpdir + "/COLORNAMES")
sizes = hex0list(tmpdir + "/SIZENAMES")
inis = hex0list(tmpdir + "/FILERESNAMES")

# Sanity check: Do the quantities match?
if len(inis) != len(colors) * len(sizes):
    print("This msstyles is invalid - there are %s colour schemes and %s font sizes yet there are %s available Visual Style configs." % (len(colors), len(sizes), len(inis)))
    sys.exit(1)

# Extract THEMES_INI TEXTFILE from the msstyles
os.mkdir(tmpdir + "/TEXTFILE")
p = subprocess.Popen(['wrestool', '--extract', '--type', "TEXTFILE", '--name', "THEMES_INI", '--raw', '--output', tmpdir + "/TEXTFILE/THEMES_INI", sys.argv[1]])
p.communicate()

name, colors, sizes = info(colors, sizes, tmpdir + "/TEXTFILE/THEMES_INI") # FIXME: Should also know whereabouts of the STRING TABLE
print(name)
print(colors)
print(sizes)
print(inis)

clrScheme = clrscheme.cls()
plaStyle = plastyle.pstyl(tmpdir)
lAf = laf.laf(tmpdir)
tools = tools.msTools(tmpdir)
os.mkdir(tmpdir + "/BITMAP")
for (clrindex, clrid) in enumerate(colors):
    # Don't bother with larger sizes yet
    ini = list(inis.keys())[len(sizes) * clrindex] #(sizecount * clrindex) + sizindex

    fil = tmpdir + "/TEXTFILE/%s" % ini
    p = subprocess.Popen(['wrestool', '--extract', '--type', "TEXTFILE", '--name', ini, '--raw', '--output', fil, sys.argv[1]])
    p.communicate()
    data = parseini(fil)

    # Register metrics onto tools
    tools.metrics = data

    themename = "%s: %s" % (name, colors[clrid])
    themefilename = filename[:-9] + clrid.replace(" ", "")
    print("Generating colour scheme for %s..." % ini)
    palette = clrScheme.palette(data)
    clrScheme.generate(palette, themename, themefilename)

    print("Generating Plasma Style for %s..." % ini)
    tbtm, tbarheight = plaStyle.generate(data, themename, themefilename, palette, tools)

    print("Generating Global Theme for %s..." % ini)
    lAf.generate(data, themename, themefilename, palette, tools, tbtm, tbarheight)


os.system("/bin/rm -rf " + tmpdir)
