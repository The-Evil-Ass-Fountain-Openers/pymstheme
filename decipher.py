#!/usr/bin/python3

def sht(strin):
    if ";" in strin:
        # Remove comments
        strin = strin.split(";")[0]
    # Remove spaces
    while len(strin) >= 1 and strin[-1] == " ":
        strin = strin[:-1]

    return strin

data = {}
idn = ""
val = ""
with open("TEXTFILE/NORMALROYALE_INI.txt") as fp:
    current = "normal"
    while line := fp.readline():
        line = line.rstrip()

        if line.startswith(";"): # Whistler's syntax uses ; as comments
            continue
        elif line.startswith("["): # Group init
            current = line[1:line.index("]")]
            subval = "normal"
            if "(" in current and ")" in current:
                subval = current[current.index("(")+1:current.index(")")]
                current = current[0:current.index("(")]

            if not current in data:
                data[current] = {"normal": {}}
            if subval not in data[current]:
                data[current][subval] = {}
        elif not current:
            continue # There shouldn't be groupless settings!
        elif " = " in line:
            idn, val = line.split(" = ")
            val = sht(val)
            if val.endswith(".bmp"):
                val = val.upper().replace("\\", "_").replace(".", "_")

            data[current][subval][sht(idn)] = val

for i in data:
    print(i+":")
    for ii in data[i]:
        print("    State:", ii)
        for iii in data[i][ii]:
            print("        " + iii + ":", data[i][ii][iii])
