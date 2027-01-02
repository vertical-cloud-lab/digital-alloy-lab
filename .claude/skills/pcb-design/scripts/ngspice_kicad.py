"""Run an ngspice deck (with a .control block) using the ngspice.dll inside KiCad on Windows: no separate install.

    python ngspice_kicad.py deck.cir        (set KICAD_BIN if KiCad 9 is not in the per-user or Program Files folder)
"""
import ctypes as c
import os
import sys

ROOTS = [os.environ.get("KICAD_BIN", ""), os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\9.0\bin"), r"C:\Program Files\KiCad\9.0\bin"]
B = next((r for r in ROOTS if r and os.path.exists(os.path.join(r, "ngspice.dll"))), None) or sys.exit("ngspice.dll not found")
os.add_dll_directory(B)
L = c.CDLL(os.path.join(B, "ngspice.dll"))


def out(s, i, u):
    t = s.decode(errors="replace")
    print(t[7:] if t[:7] in ("stdout ", "stderr ") else t)
    return 0


def leave(status, *a):
    sys.stdout.flush()
    os._exit(status)


CHAR = c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
EXIT = c.CFUNCTYPE(c.c_int, c.c_int, c.c_bool, c.c_bool, c.c_int, c.c_void_p)
BG = c.CFUNCTYPE(c.c_int, c.c_bool, c.c_int, c.c_void_p)
CB = (CHAR(out), CHAR(lambda *a: 0), EXIT(leave), BG(lambda *a: 0))
L.ngSpice_Init(CB[0], CB[1], CB[2], None, None, CB[3], None)
r = L.ngSpice_Command(("source " + sys.argv[-1].replace("\\", "/")).encode())
leave(1 if r else 0)
