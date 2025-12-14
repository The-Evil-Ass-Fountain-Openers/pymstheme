import os
import subprocess

class InvalidFileException(Exception):
    pass
class InvalidVariantException(Exception):
    pass

class data:
    def __init__(self, tmpdir, path, filename):
        self.tmp = tmpdir
        self.path = path
        self.filename = filename

        self.locales = {
            "en": "1033"
        }

    def load(self):
        # Get and extract color schemes (COLORNAMES), font sizes (SIZENAMES) and INI file names (FILERESNAMES)
        colors = self.zerogap("COLORNAMES")
        sizes = self.zerogap("SIZENAMES")
        inis = self.zerogap("FILERESNAMES", True)

        # Sanity check: Are there enough INIs for the variants?
        if len(inis) < (len(colors) * len(sizes)):
            raise InvalidFileException("Data does not exist for all the color scheme + font size combinations")


        # Get fallback names
        # Store this separately for now - we'll fuse later and warn about missing names
        name, clrs, sizs = self.themesini(colors, sizes)


        # Get the STRING TABLEs
        strings = self.strtable()

        # Replace names with those in the string table
        if "5000" in strings:
            name = strings["5000"]
        elif not name:
            # If the theme is somehow not named, give it a fallback name.
            print("DEBUG: Somehow, this msstyles has no name - using filename instead")
            name = self.filename

        # Replace colour scheme names...
        i = 1000
        for idn in colors:
            if str(i) in strings:
                colors[idn] = strings[str(i)]
            elif idn in clrs:
                # Fun Fact: This fallback is exclusive to pymstheme! In the real XP, if there was not a STRING TABLE entry
                # it would just call the entry " ", same for sizes.
                colors[idn] = clrs[idn]
            else:
                print("DEBUG: Colour scheme %s has no name, using fallback name" % colors[idn])
            i += 1

        # ...and font size names
        i = 3000
        for idn in sizes:
            if str(i) in strings:
                sizes[idn] = strings[str(i)]
            elif idn in sizs:
                sizes[idn] = sizs[idn]
            else:
                print("DEBUG: Font size %s has no name, using fallback name" % sizes[idn])
            i += 1


        # Register overrides into the INIs
        if "6000" in strings:
            for i in range(6000, int(list(strings.keys())[-1]) + 1):
                # +1 because otherwise the last one will be skipped.
                ini, sect = strings[str(i)].split("@[")
                sect, idn = sect.split("]")
                idn, val = idn.split("=")

                # lowercase non-value variables for override consistency
                sect = sect.lower()
                idn = idn.lower()

                # add the overrides to the inis
                ini = ini.upper() + "_INI"
                if ini not in inis:
                    continue
                if sect not in inis[ini]:
                    inis[ini][sect] = {}
                inis[ini][sect][idn] = val

        # Save information for further usage
        self.name = name
        self.colors = colors
        self.sizes = sizes
        self.inis = inis


    def themesini(self, colors, sizes):
        idn = None
        val = None
        p = subprocess.Popen(['wrestool', '--extract', '--type', 'TEXTFILE', '--name', 'THEMES_INI', '--raw', '--output', self.tmp + "/THEMESINI", self.path])
        p.communicate()

        # Decode the THEMESINI
        fp = self.openfile(self.tmp + "/THEMESINI")

        stylenm = None
        clrs = {}
        sizs = {}

        section = None
        name = None

        for line in fp.splitlines():
            line = line.rstrip()
            if line.startswith(";"): # Ignore comments
                continue
            elif line.startswith(" "): # Invalid syntax
                continue
            elif line.startswith("["):
                section = line[1:line.index("]")]

                # Note ID for its lines to use
                if section.lower().startswith("colorscheme."):
                    name = section[12:]
                elif section.lower().startswith("size."):
                    name = section[5:]

            elif not section: # Can't have anything else outside any sections.
                continue

            elif "=" in line:
                idn, val = line.split("=")
                idn = self.sht(idn).lower()
                val = self.sht(val)

                # Store information in respective dicts
                if section.lower() == "documentation" and idn.lower() == "displayname":
                    stylenm = val
                elif section.lower().startswith("colorscheme.") and idn.lower() == "displayname":
                    if name.lower() in colors:
                        clrs[name.lower()] = val
                    else:
                        print("DEBUG: Skipping %s which isn't a valid variant" % name)
                elif section.lower().startswith("size.") and idn.lower() == "displayname":
                    if name.lower() in sizes:
                        sizs[name.lower()] = val
                    else:
                        print("DEBUG: Skipping %s which isn't a valid size" % name)

        # Clean up redundant files
        os.remove(self.tmp + "/THEMESINI")

        return stylenm, clrs, sizs


    def loadvar(self, ini):
        if ini not in self.inis:
            raise InvalidVariantException("%s was not found in this msstyles" % ini)

        p = subprocess.Popen(['wrestool', '--extract', '--type', "TEXTFILE", '--name', ini, '--raw', '--output', self.tmp + "/THEME", self.path])
        p.communicate()

        if not os.path.isfile(self.tmp + "/THEME"):
            raise FileNotFoundError("Could not read metrics resource %s" % ini)

        # Decode the INI
        fp = self.openfile(self.tmp + "/THEME")

        result = {}
        section = None
        subval = None

        for line in fp.splitlines():
            line = line.rstrip()
            if line.startswith(";"): # Ignore comments
                continue
            elif line.startswith(" "): # Invalid syntax
                continue
            elif line.startswith("["): # Group init
                section = line[1:line.index("]")].lower()
                subval = "normal"
                if "(" in section and ")" in section:
                    subval = section[section.index("(")+1:section.index(")")]
                    section = section[0:section.index("(")]
                if not section in result:
                    result[section] = {}
                if not subval in result[section]:
                    result[section][subval] = {}

            elif not section: # Can't have anything else outside any sections.
                continue

            elif "=" in line:
                idn, val = line.split("=")
                idn = self.sht(idn).lower()
                val = self.sht(val)
                if val.upper().endswith(".BMP"):
                    val = val.upper().replace("\\", "_").replace(".", "_")

                result[section][subval][idn] = val


        # Patch in STRING TABLE values
        # FIXME: What about (states)?

        for section in self.inis[ini]:
            # Create the section if the patched values cause its existence
            if not section in result:
                result[section] = {}
                result[section]["normal"] = {}

            for idn in self.inis[ini][section]:
                result[section]["normal"][idn] = self.inis[ini][section][idn]

        # Clean up redundant files/data
        os.remove(self.tmp + "/THEME")
        self.inis[ini] = {}

        # Return data
        return result


    def strtable(self):
        # FIXME: LANG=C
        items = subprocess.run(['wrestool', '--list', '--type', 'string', self.path],
                               stdout=subprocess.PIPE, universal_newlines=True).stdout
        items = items.split("\n")

        tables = {}
        for i in items:
            if not i:
                continue
            name = i.split("--name=")[1].split(" ")[0]
            lang = i.split("--language=")[1].split(" ")[0]

            if name not in tables:
                tables[name] = []
            tables[name].append(lang)

        # Get the strings appropriate to the system locale
        strings = {}

        # FIXME: Get locale and match to appropriate locale - will do when finishing up
        for i in tables:
            locale = "0"
            if self.locales["en"] in tables[i]:
                locale = self.locales["en"]
            p = subprocess.Popen(['wrestool', '--extract', '--type', 'string', '--name', i, '--language', locale, '--raw', '--output', self.tmp + "/STRING", self.path])
            p.communicate()

            if not os.path.isfile(self.tmp + "/STRING"):
                raise FileNotFoundError("Could not read %s in STRING TABLE" % i)

            # STRING TABLEs are weird:
            # - any 00 padding at the start and end ARE actually strings - they're just null values
            # - a resource always has 16 strings, starting at 0 and ending at 15
            # - the ID of the string, in the resource, is calculated by the above 0 to 15 position + (the resource's ID - 1)
            #    e.g.: 63's 1st string = 16(63 - 1) + 0 (remember, STRING TABLE starts at 0 not 1)
            # - the first byte of the string can be translated to decimal, and when translated == the number of bytes that the string is formed with (excluding the inbetween 00s)
            #    for example, "MSX" would be 3 letters long, thus 3 bytes long meaning the bytes before the string are: 03 00.
            # - despite otherwise being redundant, inside the string the 00s are mandatory to include as they are part of its UTF-16 encoding - 30 follows Japanese symbols, for example, rather than 00.

            with open(self.tmp + "/STRING", "rb") as fp:
                hexa = fp.read().hex(' ').split(' ')
                # The the inbetween (odd-number index) 00s are necessary for utf-16 - they change to 30 after Japanese symbols, etc.

                current = 0
                last = 0
                ii = 0
                while ii < len(hexa):
                    # Get the 'string length' byte's value in decimal, and double it to include 00s
                    num = int(hexa[ii], 16) * 2

                    # Skip to the start of the string
                    ii += 2
                    # Calculate the last byte by adding the length to string's location
                    last = ii + num

                    # Assemble the string's bytes
                    stri = ""
                    for iii in range(ii, last): # Above math is used as iii never == last during this for loop
                        stri = stri + hexa[iii]

                    # Assemble the string and ID
                    if stri != "": # omit empty strings
                        idn = (16 * (int(i) - 1)) + current
                        strings[str(idn)] = bytes.fromhex(stri).decode('utf-16')

                    ii = last
                    current += 1

            os.remove(self.tmp + "/STRING")

        return strings


    def zerogap(self, idn, alt=False):
        p = subprocess.Popen(['wrestool', '--extract', '--type', idn, '--name', "1", '--raw', '--output', self.tmp + "/%s" % idn, self.path])
        p.communicate()

        if not os.path.isfile(self.tmp + "/%s" % idn):
            raise FileNotFoundError("Could not read %s in msstyles" % idn)

        result = {}
        with open(self.tmp + "/%s" % idn, "rb") as fp:
            hexa = fp.read().hex(' ').split(' ')

            first = 0
            for i, val in enumerate(hexa):
                # Skip the 00s inbetween (at odd indexes)
                if i % 2:
                    continue

                if val == "00" and hexa[i+1] == "00":
                    # Terminator found...
                    if (i - first) > 2:
                        # ...after a non-empty string
                        valu = ""
                        for ii in range(first, i):
                            if hexa[ii] != "00":
                                valu = valu + hexa[ii]

                        # Add to dict
                        ii = bytes.fromhex(valu).decode('windows-1255')
                        if alt:
                            result[ii] = {}
                        else:
                            result[ii.lower()] = ii

                    # Bump first to start of next string
                    first = i + 2

        # Clean up redundant files
        os.remove(self.tmp + "/%s" % idn)
        return result


    def openfile(self, path):
        # Open the INI as hex
        with open(path, "rb") as fp:
            data = fp.read().hex(' ').split(' ')

        # XP msstyles INI can come in 2 formats:
        # - windows-1255, which splits each character between 00s
        # - utf-16-le
        #
        # To make the INIs readable, we need to check their headers and decode appropriately
        # We fallback to windows-1255 as a generic header assumption.
        if data[0] == "ff" and data[1] == "fe" and not (data[2] == "00" and data[3] == "00"):
            # 00, 00 at the end is a different UTF format.
            print("Debug: Detected utf-16le in this variant...")
            fp = bytes.fromhex("".join(data)).decode('utf-16-le')
        else:
            # data = list(filter(lambda x: x!="00", data))
            # fp = bytes.fromhex("".join(data)).decode('windows-1255')
            fp = bytes.fromhex("".join(data)).decode('utf-16')
        return fp


    def sht(self, strin):
        if ";" in strin:
            # Remove comments
            strin = strin.split(";")[0]
        # Remove spaces after text
        while len(strin) >= 1 and strin[-1] == " ":
            strin = strin[:-1]
        # Remove prefix spaces
        while len(strin) >= 1 and strin[0] == " ":
            strin = strin[1:]

        return strin

