"""Two-section shaft: round part A with a D-shaped bore, hex part B.

Part A sits on z=0..A_LEN with the D-hole open at the bottom face;
part B continues on top. Dimensions in mm.
"""
import math

import manifold3d as m
import numpy as np
import trimesh

# Part A: cylinder
A_DIA = 14.0
A_LEN = 20.0

# D-shaped bore in part A
HOLE_DIA = 6.0
HOLE_ACROSS_FLAT = 5.4  # flat face to opposite round side
HOLE_DEPTH = 15.0
HOLE_CLEARANCE = 0.0  # added to diameter and across-flat for print fit

# Part B: hex
B_LEN = 24.0
B_ACROSS_FLATS = 8.5

SEGMENTS = 256


def d_profile(dia, across_flat):
    r = dia / 2
    circle = m.CrossSection.circle(r, SEGMENTS)
    # keep everything below the flat at y = across_flat - r
    keep = m.CrossSection.square([dia * 2, dia * 2]).translate([-dia, across_flat - r - dia * 2])
    return circle ^ keep


def hex_profile(across_flats):
    circumradius = across_flats / 2 / math.cos(math.pi / 6)
    return m.CrossSection.circle(circumradius, 6)


def build():
    part_a = m.Manifold.cylinder(A_LEN, A_DIA / 2, A_DIA / 2, SEGMENTS)
    part_b = hex_profile(B_ACROSS_FLATS).extrude(B_LEN).translate([0, 0, A_LEN])

    hole = d_profile(HOLE_DIA + HOLE_CLEARANCE, HOLE_ACROSS_FLAT + HOLE_CLEARANCE)
    # start slightly below z=0 so the bore opens cleanly
    bore = hole.extrude(HOLE_DEPTH + 0.01).translate([0, 0, -0.01])

    return (part_a + part_b) - bore


def to_trimesh(manifold):
    mesh = manifold.to_mesh()
    return trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)


if __name__ == "__main__":
    shaft = build()
    tm = to_trimesh(shaft)
    tm.export("shaft.stl")
    tm.export("shaft.3mf")
    print(f"watertight={tm.is_watertight} volume={shaft.volume():.1f} mm^3")
    print("bounds:", np.round(tm.bounds, 3).tolist())
