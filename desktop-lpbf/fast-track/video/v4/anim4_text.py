"""Video v4 (#363): US spelling for the model's part labels wherever they are shown or written (anim4.py's on-screen
text uses the same function), without importing the renderer."""
import re


def us_spelling(s):
    for a, b in (("Anodised", "Anodized"), ("anodised", "anodized"), ("Fibreglass", "Fiberglass"),
                 ("fibreglass", "fiberglass"), ("colour", "color"), ("aluminium", "aluminum"), ("centre", "center"),
                 ("Centre", "Center"), ("litre", "liter"), ("metre", "meter"), ("grey", "gray"), ("Grey", "Gray"),
                 ("catalogue", "catalog")):
        s = s.replace(a, b)
    return re.sub(r"\bround the\b", "around the", s)
