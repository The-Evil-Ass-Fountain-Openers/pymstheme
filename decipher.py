#!/usr/bin/python3
import sys
import os
import tempfile
import subprocess
import clrscheme, plastyle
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


def info(path):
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
            elif current.lower().startswith("file."):
                name = current[5:]
                inis[name] = {"textfile": name.upper() + "_INI"}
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
                clrschm[name] = val
            elif current.lower().startswith("size.") and idn.lower() == "displayname":
                fntsize[name] = val
            elif current.lower().startswith("file."):
                if idn.lower() == "colorschemes":
                    inis[name]["clrschm"] = val
                elif idn.lower() == "sizes":
                    inis[name]["fntsize"] = val

    return stylenm, clrschm, fntsize, inis


# Extract THEMES_INI TEXTFILE from the msstyles
os.mkdir(tmpdir + "/TEXTFILE")
p = subprocess.Popen(['wrestool', '--extract', '--type', "TEXTFILE", '--name', "THEMES_INI", '--raw', '--output', tmpdir + "/TEXTFILE/THEMES_INI", sys.argv[1]])
p.communicate()

name, clrschm, fntsize, inis = info(tmpdir + "/TEXTFILE/THEMES_INI")
print(name)
print(clrschm)
print(fntsize)
print(inis)

normalsize = list(fntsize.keys())[0]
clrScheme = clrscheme.cls()
plaStyle = plastyle.pstyl(tmpdir)
for ini in inis:
    if inis[ini]["fntsize"] != normalsize:
        continue # Don't bother with larger sizes yet
    # if inis[ini]["clrschm"] not in clrschm:
    #     continue # Invalid colour scheme (404)

    fil = tmpdir + "/TEXTFILE/%s" % inis[ini]["textfile"]
    p = subprocess.Popen(['wrestool', '--extract', '--type', "TEXTFILE", '--name', inis[ini]["textfile"], '--raw', '--output', fil, sys.argv[1]])
    p.communicate()
    data = parseini(fil)

    themename = "%s: %s" % (name, clrschm[inis[ini]["clrschm"]])
    themefilename = filename[:-9] + inis[ini]["clrschm"].replace(" ", "")
    print("Generating colour scheme for %s..." % ini)
    clrScheme.generate(data, themename, themefilename)

    print("Generating Plasma Style for %s..." % ini)
    plaStyle.generate(data, themename, themefilename)


#os.system("/bin/rm -rf " + tmpdir)
