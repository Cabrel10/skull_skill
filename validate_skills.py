#!/usr/bin/env python3
"""
validate_skills.py — Validation des skill.md pour Manus
Règles : nom exact skill.md, max 100 lignes, frontmatter YAML avec name + description.
Usage : python3 validate_skills.py [répertoire]  (défaut : répertoire courant)
"""
import re
import sys
from pathlib import Path

MAX_LINES = 100
REQUIRED = ["name", "description"]


def check(path: Path, root: Path):
    rel = path.relative_to(root)
    errors, warnings = [], []
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    n = len(lines)

    # Longueur
    if n > MAX_LINES:
        errors.append(f"[LONGUEUR] {n} lignes > {MAX_LINES}")
    elif n > 90:
        warnings.append(f"[LONGUEUR] {n} lignes (proche limite)")

    # Frontmatter
    if not content.startswith("---"):
        errors.append("[FRONTMATTER] manquant (doit commencer par ---)")
    else:
        end = content.find("\n---", 3)
        if end == -1:
            errors.append("[FRONTMATTER] non fermé")
        else:
            fm = content[3:end]
            found = {l.partition(":")[0].strip() for l in fm.splitlines() if ":" in l}
            for f in REQUIRED:
                if f not in found:
                    errors.append(f"[FRONTMATTER] champ manquant : '{f}'")

    # Blocs de code non fermés
    if sum(1 for l in lines if l.strip().startswith("```")) % 2 != 0:
        errors.append("[MARKDOWN] bloc ``` non fermé")

    return rel, errors, warnings


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    all_md = list(root.rglob("*.md"))

    # Fichiers mal nommés
    bad = [f for f in all_md if f.name.upper() == "SKILL.MD" and f.name != "skill.md"]
    skills = [f for f in all_md if f.name == "skill.md"]

    ok, ko = 0, 0
    print(f"\n{'='*55}")
    print(f"  Validation skill.md — {len(skills)} fichiers trouvés")
    print(f"{'='*55}\n")

    for b in bad:
        print(f"  ✗ [NOM] {b.relative_to(root)} → renommer en skill.md (minuscule)")
        ko += 1

    for s in sorted(skills):
        rel, errors, warnings = check(s, root)
        if errors:
            ko += 1
            for e in errors:
                print(f"  ✗ {rel} : {e}")
        else:
            ok += 1
            if warnings:
                for w in warnings:
                    print(f"  ⚠ {rel} : {w}")
            else:
                print(f"  ✓ {rel}")

    print(f"\n  Résultat : {ok} valides, {ko} erreur(s)\n")
    if ko:
        print("  → Corriger avec : python3 tools/build_all_skills.py\n")
    sys.exit(0 if ko == 0 else 1)


if __name__ == "__main__":
    main()
