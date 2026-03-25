import os
import random
import math
from pathlib import Path
from typing import Dict, List, Tuple

from dotenv import load_dotenv
from mp_api.client import MPRester
from pymatgen.analysis.local_env import CrystalNN


class MissingAPIKeyError(Exception):
    """Raised when the Materials Project API key is not configured."""


def _parse_composition(formula: str) -> List[str]:
    """Expand a chemical formula into a list of element symbols."""
    import re

    pattern = r"([A-Z][a-z]?)(\d*)"
    matches = re.findall(pattern, formula)
    elements: List[str] = []
    for element, count in matches:
        n = int(count) if count else 1
        elements.extend([element] * n)
    return elements or ["X"]


def _counts_from_formula(formula: str) -> Dict[str, float]:
    import re

    pattern = r"([A-Z][a-z]?)(\d*)"
    matches = re.findall(pattern, formula)
    counts: Dict[str, float] = {}
    for el, count in matches:
        counts[el] = counts.get(el, 0.0) + (float(count) if count else 1.0)
    return counts


def _normalized_vector(counts: Dict[str, float], basis: List[str]) -> List[float]:
    vec = [counts.get(el, 0.0) for el in basis]
    total = sum(vec) or 1.0
    return [v / total for v in vec]


def mock_structure(composition: str) -> Dict[str, List[Dict[str, float]]]:
    """
    Deterministic mock structure used as a fallback when real data
    is unavailable. Places atoms on a simple sphere using a golden-angle
    layout to avoid overlap and uses real element symbols from the formula.
    """
    elems = _parse_composition(composition)
    atoms: List[Dict[str, float]] = []
    phi = (1 + 5**0.5) / 2  # golden ratio
    for i, el in enumerate(elems):
        # Spherical Fibonacci points
        theta = 2 * 3.1415926535 * (i / phi)
        z = 1 - (2 * i + 1) / len(elems)
        r = (1 - z * z) ** 0.5
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        atoms.append({"element": el, "x": x, "y": y, "z": z})

    atoms, _ = _normalize_atoms_and_scale_lattice(atoms)
    bbox = _bbox_from_atoms(atoms)
    bonds = _build_simple_bonds(atoms, neighbors_per_atom=2)
    return {
        "atoms": atoms,
        "bonds": bonds,
        "bbox": bbox,
        "lattice": None,
        "source": "mock",
        "is_real": False,
        "used_formula": composition,
    }


def get_material_structure(composition: str) -> Dict[str, List[Dict[str, float]]]:
    """
    Fetch crystal structure information for a composition using the Materials
    Project API. Falls back to a deterministic mock structure if no result is
    found or the API fails.
    """
    base_dir = Path(__file__).resolve().parent.parent
    load_dotenv(base_dir / ".env")
    api_key = os.getenv("MP_API_KEY")
    if not api_key:
        raise MissingAPIKeyError("MP_API_KEY is missing. Set it in backend/.env")

    try:
        with MPRester(api_key, max_retries=0, timeout=6) as mpr:
            # 1) strict formula match
            docs = mpr.materials.summary.search(
                formula=composition,
                fields=["structure", "formula_pretty"],
            )
            used_formula = composition
            is_real = True

            # 2) relaxed: search by elements if nothing found; choose closest stoichiometry
            if not docs:
                elems = _parse_composition(composition)
                target_counts = _counts_from_formula(composition)
                target_elements = set(target_counts.keys())

                relaxed = mpr.materials.summary.search(
                    elements=elems,
                    fields=["structure", "formula_pretty"],
                )
                is_real = False
                if relaxed:
                    basis = sorted(target_elements)
                    target_vec = _normalized_vector(target_counts, basis)

                    def score(doc):
                        try:
                            doc_counts = _counts_from_formula(doc.formula_pretty)
                            if set(doc_counts.keys()) != target_elements:
                                return 1e6  # enforce same element set
                            doc_vec = _normalized_vector(doc_counts, basis)
                            dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(target_vec, doc_vec)))
                        except Exception:
                            dist = 1e6
                        return dist

                    relaxed_sorted = sorted(relaxed, key=score)
                    best = relaxed_sorted[0]
                    best_dist = score(best)
                    # accept only if very close stoichiometry
                    if best_dist < 0.08:
                        docs = [best]
                        used_formula = best.formula_pretty
                    else:
                        docs = []
    except Exception as exc:  # noqa: BLE001
        print(f"Materials Project API failure for {composition}: {exc}")
        return mock_structure(composition)

    if not docs:
        return mock_structure(composition)

    structure = docs[0].structure
    # Build a small supercell for periodic context
    structure = structure * (2, 2, 2)
    # Guardrail: if returned structure diverges too much from target stoichiometry or is oversized, fall back to mock
    target_counts = _counts_from_formula(composition)
    target_elements = set(target_counts.keys())
    try:
        returned_counts = _counts_from_formula(docs[0].formula_pretty)
    except Exception:
        returned_counts = {}
    returned_elements = set(returned_counts.keys())
    if returned_elements != target_elements:
        return mock_structure(composition)
    basis = sorted(target_elements)
    target_vec = _normalized_vector(target_counts, basis)
    returned_vec = _normalized_vector(returned_counts, basis)
    stoich_dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(target_vec, returned_vec)))
    if stoich_dist > 0.05 or len(structure.sites) > 60:
        return mock_structure(composition)

    try:
        raw_atoms = [
            {
                "element": site.species_string,
                "x": float(site.coords[0]),
                "y": float(site.coords[1]),
                "z": float(site.coords[2]),
            }
            for site in structure.sites
        ]
        lattice = structure.lattice.matrix.tolist()
        atoms, lattice_scaled = _normalize_atoms_and_scale_lattice(raw_atoms, lattice)
        bbox = _bbox_from_atoms(atoms)
        bonds = _extract_crystalnn_bonds(structure, atom_count=len(atoms))
    except Exception as exc:  # noqa: BLE001
        print(f"Failed to parse structure for {composition}: {exc}")
        return mock_structure(composition)

    return {
        "atoms": atoms,
        "bonds": bonds,
        "bbox": bbox,
        "lattice": lattice_scaled,
        "source": "mp",
        "is_real": is_real,
        "used_formula": used_formula,
    }


def _normalize_atoms_and_scale_lattice(
    atoms: List[Dict[str, float]],
    lattice: List[List[float]] | None = None,
) -> Tuple[List[Dict[str, float]], List[List[float]] | None]:
    if not atoms:
        return atoms, lattice
    cx = sum(a["x"] for a in atoms) / len(atoms)
    cy = sum(a["y"] for a in atoms) / len(atoms)
    cz = sum(a["z"] for a in atoms) / len(atoms)
    for a in atoms:
        a["x"] -= cx
        a["y"] -= cy
        a["z"] -= cz

    max_abs = max(
        max(abs(a["x"]), abs(a["y"]), abs(a["z"]))
        for a in atoms
    ) or 1.0
    # scale to fit roughly inside [-5, 5] cube
    scale = 5.0 / max_abs
    for a in atoms:
        a["x"] *= scale
        a["y"] *= scale
        a["z"] *= scale
    scaled_lattice = None
    if lattice:
        scaled_lattice = [[coord * scale for coord in vec] for vec in lattice]
    return atoms, scaled_lattice


def _bbox_from_atoms(atoms: List[Dict[str, float]]) -> Dict[str, Dict[str, float]]:
    if not atoms:
        return {"min": {"x": 0, "y": 0, "z": 0}, "max": {"x": 0, "y": 0, "z": 0}}
    return {
        "min": {
            "x": min(a["x"] for a in atoms),
            "y": min(a["y"] for a in atoms),
            "z": min(a["z"] for a in atoms),
        },
        "max": {
            "x": max(a["x"] for a in atoms),
            "y": max(a["y"] for a in atoms),
            "z": max(a["z"] for a in atoms),
        },
    }


def _extract_crystalnn_bonds(
    structure,
    atom_count: int,
    max_distance: float = 2.8,
    max_bonds_per_atom: int = 3,
) -> List[Dict[str, int]]:
    """
    Use CrystalNN for chemically meaningful neighbors.
    Falls back to an empty list if CrystalNN cannot evaluate the structure.
    """
    cnn = CrystalNN()
    candidate_edges: Dict[Tuple[int, int], float] = {}
    degree = [0] * atom_count
    bonds: List[Dict[str, int]] = []
    try:
        for i in range(atom_count):
            neighbors = cnn.get_nn_info(structure, i)[:3]
            for neighbor in neighbors:
                j = int(neighbor["site_index"])
                if i == j:
                    continue
                dist = float(structure.get_distance(i, j))
                if dist > max_distance:
                    continue
                a = min(i, j)
                b = max(i, j)
                key = (a, b)
                if key not in candidate_edges or dist < candidate_edges[key]:
                    candidate_edges[key] = dist
    except Exception as exc:  # noqa: BLE001
        print(f"CrystalNN bond extraction failed: {exc}")
        return []

    # Prefer local/shorter edges while limiting coordination per atom.
    for (a, b), _dist in sorted(candidate_edges.items(), key=lambda item: item[1]):
        if degree[a] >= max_bonds_per_atom or degree[b] >= max_bonds_per_atom:
            continue
        degree[a] += 1
        degree[b] += 1
        bonds.append({"a": a, "b": b})
    return bonds


def _empty_response(composition: str, reason: str | None = None) -> Dict[str, List[Dict[str, float]]]:
    if reason:
        print(f"Empty response for {composition}: {reason}")
    return {
        "atoms": [],
        "bonds": [],
        "bbox": None,
        "lattice": None,
        "source": "not_found",
        "is_real": False,
        "used_formula": composition,
        "error": reason or "Material not found",
    }


def _build_simple_bonds(
    atoms: List[Dict[str, float]],
    neighbors_per_atom: int = 2,
    max_distance: float = 2.8,
) -> List[Dict[str, int]]:
    """
    Lightweight fallback bonds based on nearest neighbors.
    """
    if len(atoms) < 2:
        return []
    edges = set()
    for i in range(len(atoms)):
        dists = []
        for j in range(len(atoms)):
            if i == j:
                continue
            if atoms[i]["element"] == atoms[j]["element"]:
                continue
            dx = atoms[i]["x"] - atoms[j]["x"]
            dy = atoms[i]["y"] - atoms[j]["y"]
            dz = atoms[i]["z"] - atoms[j]["z"]
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            if dist > max_distance:
                continue
            dists.append((dist, j))
        dists.sort(key=lambda x: x[0])
        for _, j in dists[:neighbors_per_atom]:
            a = min(i, j)
            b = max(i, j)
            edges.add((a, b))
    return [{"a": a, "b": b} for a, b in sorted(edges)]
