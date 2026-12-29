import csv
from pathlib import Path

good = []
broken = []
files = sorted(Path("exports").glob("*.kl3"))

for file in files:
    lines = file.read_text(encoding="utf-8-sig").splitlines()
    print(file.name, "has", len(lines), "lines")

    for number, line in enumerate(lines, start=1):
        line = line.strip()
        if not line.startswith("R|"):
            continue  # only bag lines are checked

        parts = line.split("|")
        reason = ""

        # Rule 1: a bag line has exactly 9 parts
        if len(parts) != 9:
            reason = "does not have 9 parts"
        else:
            # Rule 2: the checksum must match (XOR of the text before the last |)
            total = 0
            for character in line.rsplit("|", 1)[0]:
                total ^= ord(character)
            if parts[8].upper() != format(total, "02X"):
                reason = "wrong checksum"
            # Rule 3: the weight must be a number (a comma is also allowed)
            elif not parts[4].replace(",", ".", 1).replace(".", "", 1).isdigit() \
                    or parts[4].startswith((".", ",")) or parts[4].endswith((".", ",")):
                reason = "weight is not a number"

        if reason:
            broken.append([file.name, number, reason, line])
        else:
            good.append([file.name, number, line])

for file_name, number, reason, line in broken:
    print(file_name, "line", number, "-", reason, "-", line)

with open("good_lines.csv", "w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["file", "line_number", "line"])
    writer.writerows(good)

with open("broken_lines.csv", "w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["file", "line_number", "reason", "line"])
    writer.writerows(broken)

print("Files:", len(files), "Good:", len(good), "Broken:", len(broken))
