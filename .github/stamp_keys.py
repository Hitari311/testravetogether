# Puts the GIF key and the connection relay (repo secrets) into a copy of the page,
# so the copy built into the apps (used when the site can't be reached) works fully.
import os, sys
for path in sys.argv[1:]:
    h = open(path, encoding="utf-8").read()
    for ph, env in (("__GIPHY_KEY__", "GIPHY_KEY"), ("__TURN_URL__", "TURN_URL")):
        v = (os.environ.get(env) or "").strip()
        if v: h = h.replace(ph, v)
    open(path, "w", encoding="utf-8").write(h)
