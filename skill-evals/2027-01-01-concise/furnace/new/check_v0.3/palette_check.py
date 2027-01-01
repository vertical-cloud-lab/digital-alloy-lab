"""Colorblind-safety check for the categorical colors used in the figures (computed, not eyeballed).
CVD simulation: Machado et al. 2009 matrices at full severity on linear sRGB; distance: OKLab Delta E x 100.
Targets: adjacent-pair CVD Delta E >= 8, normal-vision Delta E >= 15, contrast >= 3:1 against the white surface."""
import itertools
import sys
import numpy as np

MACHADO = {
    'protan': np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    'deutan': np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    'tritan': np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}


def hex2lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def oklab(lin):
    lin = np.clip(lin, 0, 1)
    l, m, s = (np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                         [0.2119034982, 0.6806995451, 0.1073969566],
                         [0.0883024619, 0.2817188376, 0.6299787005]]) @ lin) ** (1 / 3)
    return np.array([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s])


def contrast(h, bg='#FFFFFF'):
    Y = lambda x: float(np.dot([0.2126, 0.7152, 0.0722], hex2lin(x)))
    a, b = sorted([Y(h), Y(bg)])
    return (b + 0.05) / (a + 0.05)


def check(colors, pairs='all'):
    ok = True
    rows = []
    prs = list(itertools.combinations(range(len(colors)), 2)) if pairs == 'all' else [(i, i + 1) for i in range(len(colors) - 1)]
    for i, j in prs:
        li, lj = hex2lin(colors[i]), hex2lin(colors[j])
        dn = 100 * np.linalg.norm(oklab(li) - oklab(lj))
        dc = {k: 100 * np.linalg.norm(oklab(M @ li) - oklab(M @ lj)) for k, M in MACHADO.items()}
        worst = min(dc.values())
        good = dn >= 15 and worst >= 8
        ok &= good
        rows.append(f"{colors[i]} vs {colors[j]}: normal {dn:5.1f}  protan {dc['protan']:5.1f}  deutan {dc['deutan']:5.1f}  tritan {dc['tritan']:5.1f}  {'ok' if good else 'FAIL'}")
    for c in colors:
        cr = contrast(c)
        ok &= cr >= 3.0
        rows.append(f"{c} contrast on white {cr:.2f}:1 {'ok' if cr >= 3 else 'FAIL'}")
    return ok, rows


if __name__ == '__main__':
    cols = sys.argv[1].split(',')
    ok, rows = check(cols, sys.argv[2] if len(sys.argv) > 2 else 'all')
    print('\n'.join(rows))
    print('PALETTE OK' if ok else 'PALETTE FAILS')
