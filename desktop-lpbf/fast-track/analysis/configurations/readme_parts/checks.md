## 8. Convergence checks, meshes and seeds

The request asks for a convergence check on every finite-element and CFD case reported. Each line below compares one
quantity on two meshes of the same case (or, where marked, at two time steps on one mesh); the change is the finer
one's value against the coarser one's.

{{convergence_table}}

For the structure cases the table shows the first natural frequency. The lens's drop changes by up to 3 % between
meshes and the spot shift under gravity by up to 5 %; those rows are in `struct/convergence.csv`.

In the thermal rows, the laser heat for +10 K is interpolated between the powers that both meshes ran. That is why
the three-bar bed's row reads 44.8 W where the full sweep, with more powers, gives the 45.5 W quoted in section 2.

**Meshes.**

- **Structure:** second-order tetrahedra (C3D10) from gmsh with one largest element size across the frame: 12 mm for
  the reported values, and 16, 9 and 7 mm for the checks above. CalculiX's direct solver, and ARPACK for the modes. The joints are
  springs, so the mesh does not set their stiffness.
- **Thermal:** the repo's own finite-element code (`analysis/fea/ft_thermal.py`) on linear tetrahedra from gmsh. Each
  body is meshed on its own and the bodies are joined by surface couplings. The mesh scale is 1.3 for the transient
  cases and 1.0 for the steady ones, with 0.7 to 0.85 for the checks. Node counts and time steps are in
  [`thermal/README.md`](thermal/README.md).
- **Gas:** OpenFOAM v2406, steady `simpleFoam` with the k-ω SST model. One factor scales the cell size at every
  refinement level: coarse 1.6, medium 1.0 (the mesh of the repo's earlier cases), fine 0.8 and, for the Ø40 bed in the box and in
  the cube, extra fine 0.63. Cell counts and the Richardson estimate for each case are in [`gas/README.md`](gas/README.md).

**Seeds.**

| Where | Seed |
|---|---|
| Spatter tracking in the gas flow (`gas_spatter.py`): launch points on the build area | 20261211 |
| Powder DEM (PR 355's runs, copied): hopper diameters 21, packing 4, refill 1000 plus the chunk number, refill diameters 91; spread diameters 17, packing 8, floor bumps 1 | unchanged |
| Process window, power, thermal finite elements, structure | none: these are deterministic |

Mesh generation (gmsh, snappyHexMesh) is deterministic for a given input and thread count; the structure and thermal
runs used one thread each.
