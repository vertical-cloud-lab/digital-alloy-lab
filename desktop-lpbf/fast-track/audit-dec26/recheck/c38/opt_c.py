"""Decision 20, option (c), on a joined tree: the hold takes the build, and inside the hold an open lid, a pressed
E-stop or K1 off with heat commanded switches the heaters off and keeps them off until the resume's SAFETY RESET."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]) / "ftctl" / "supervisor.py"
t = p.read_text()
def once(old, new):
    global t
    assert t.count(old) == 1, old
    t = t.replace(old, new)
once("        state = self.sm.state\n        if not s[\"LID_CLOSED\"]:\n",
     "        state = self.sm.state\n"
     "        if self.held:                   # decision 20 (c): the hold keeps the build; the lid or the E-stop keeps it cold\n"
     "            if not (s[\"LID_CLOSED\"] and s.get(\"ESTOP_OK\", True)) or (self.heating and not s[\"K1_ON\"]):\n"
     "                self._hold_cold = True\n"
     "                if self.heating:\n"
     "                    self.heaters(False)\n"
     "            return\n"
     "        if not s[\"LID_CLOSED\"]:\n")
once("        elif not self.heating and ppm < 0.8 * lim:\n",
     "        elif not self.heating and ppm < 0.8 * lim and not self._hold_cold:\n")
once("        self.held = False\n        self._chain_watch = True\n        self._clear_request_file()\n",
     "        self.held = self._hold_cold = False\n        self._chain_watch = True\n        self._clear_request_file()\n")
t = t.replace("        self.held = False\n", "        self.held = False\n        self._hold_cold = False\n", 1)   # __init__, the first
p.write_text(t)
print("ok")
