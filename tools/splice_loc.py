import os, re, sys
loc_id, target, newfile = sys.argv[1:4]
t = open(target, encoding="utf-8").read().replace("\r\n", "\n")
new = open(newfile, encoding="utf-8").read().replace("\r\n", "\n")
m = re.search(r'(?ms)^@loc\("%s".*?(?=^@loc\(|\Z)' % re.escape(loc_id), t)
if not m:
    print("NOT FOUND", loc_id); sys.exit(1)
t = t[:m.start()] + new.rstrip() + "\n\n\n" + t[m.end():]
open(target, "w", encoding="utf-8", newline="\n").write(t.rstrip() + "\n")
print("spliced", loc_id)
