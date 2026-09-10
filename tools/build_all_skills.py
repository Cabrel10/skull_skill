#!/usr/bin/env python3
"""
build_all_skills.py — Télécharge, convertit et place tous les skill.md pour skull_skill
Contrainte Manus : nom exact skill.md (minuscule), max 100 lignes, frontmatter YAML name+description
"""
import re
import urllib.request
from pathlib import Path

MAX_LINES = 100

CATALOG = [
    # (slug_dossier, repo, chemin_dans_repo, catégorie)
    # SÉCURITÉ
    ("security-and-hardening",   "addyosmani/agent-skills",           "skills/security-and-hardening/SKILL.md",              "security"),
    ("ci-cd-and-automation",     "addyosmani/agent-skills",           "skills/ci-cd-and-automation/SKILL.md",                "security"),
    ("secure-code-guardian",     "Jeffallan/claude-skills",           "skills/secure-code-guardian/SKILL.md",                "security"),
    # ARCHITECTURE
    ("microservices-architect",  "Jeffallan/claude-skills",           "skills/microservices-architect/SKILL.md",             "architecture"),
    ("architecture-designer",    "Jeffallan/claude-skills",           "skills/architecture-designer/SKILL.md",               "architecture"),
    ("java-architect",           "Jeffallan/claude-skills",           "skills/java-architect/SKILL.md",                      "architecture"),
    # API / GATEWAY
    ("api-and-interface-design", "addyosmani/agent-skills",           "skills/api-and-interface-design/SKILL.md",            "api-gateway"),
    ("observability",            "addyosmani/agent-skills",           "skills/observability-and-instrumentation/SKILL.md",   "api-gateway"),
    # MLOPS
    ("mlops-automation",         "MLOps-Courses/mlops-coding-skills", "mlops-automation/SKILL.md",                           "mlops"),
    ("mlops-validation",         "MLOps-Courses/mlops-coding-skills", "mlops-validation/SKILL.md",                           "mlops"),
    ("mlops-observability",      "MLOps-Courses/mlops-coding-skills", "mlops-observability/SKILL.md",                        "mlops"),
    ("mlops-industrialization",  "MLOps-Courses/mlops-coding-skills", "mlops-industrialization/SKILL.md",                    "mlops"),
    # TRADING
    ("risk-management",          "agiprolabs/claude-trading-skills",  "skills/risk-management/SKILL.md",                    "trading"),
    ("strategy-framework",       "agiprolabs/claude-trading-skills",  "skills/strategy-framework/SKILL.md",                 "trading"),
    ("walk-forward-validation",  "agiprolabs/claude-trading-skills",  "skills/walk-forward-validation/SKILL.md",            "trading"),
    # GOLANG
    ("golang-concurrency",       "samber/cc-skills-golang",           "skills/golang-concurrency/SKILL.md",                 "golang"),
    ("golang-context",           "samber/cc-skills-golang",           "skills/golang-context/SKILL.md",                     "golang"),
    ("golang-testing",           "samber/cc-skills-golang",           "skills/golang-testing/SKILL.md",                     "golang"),
    ("golang-pro",               "Jeffallan/claude-skills",           "skills/golang-pro/SKILL.md",                         "golang"),
    # PYTHON / JAVA
    ("spring-boot-engineer",     "Jeffallan/claude-skills",           "skills/spring-boot-engineer/SKILL.md",               "python-java"),
]

PRIORITY_SECTIONS = [
    "when to use", "overview", "process", "core principles",
    "key rules", "rules", "always do", "never do",
    "quick reference", "workflow", "steps", "checklist", "examples",
]
DROP_SECTIONS = [
    "references", "see also", "further reading", "appendix",
    "changelog", "contributing", "credits", "table of contents", "toc",
    "rationale", "background", "motivation", "history",
]


def fetch(repo, path):
    for branch in ("main", "master"):
        url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                if r.status == 200:
                    return r.read().decode("utf-8")
        except Exception:
            continue
    return None


def parse_frontmatter(content):
    if content.startswith("---"):
        end = content.find("\n---", 3)
        if end != -1:
            fm = content[3:end].strip()
            body = content[end + 4:].strip()
            meta = {}
            for line in fm.splitlines():
                if ":" in line:
                    k, _, v = line.partition(":")
                    meta[k.strip()] = v.strip()
            return meta, body
    return {}, content


def build_frontmatter(meta):
    name = meta.get("name", "")
    desc = meta.get("description", "")
    if "\n" in desc:
        desc = desc.split("\n")[0].strip()
    if len(desc) > 280:
        desc = desc[:277] + "..."
    return f"---\nname: {name}\ndescription: {desc}\n---"


def sec_priority(title):
    t = title.lower().strip("#").strip()
    for i, kw in enumerate(PRIORITY_SECTIONS):
        if kw in t:
            return i
    for kw in DROP_SECTIONS:
        if kw in t:
            return 200
    return 50


def split_sections(body):
    sections, cur_title, cur_lines = [], "", []
    for line in body.splitlines():
        if re.match(r"^#{1,3}\s", line):
            if cur_lines or cur_title:
                sections.append((cur_title, "\n".join(cur_lines)))
            cur_title, cur_lines = line, []
        else:
            cur_lines.append(line)
    if cur_lines or cur_title:
        sections.append((cur_title, "\n".join(cur_lines)))
    return sections


def close_open_code_blocks(text: str) -> str:
    """Ferme les blocs ``` ouverts s'il y en a un nombre impair."""
    count = sum(1 for l in text.splitlines() if l.strip().startswith("```"))
    if count % 2 != 0:
        text = text.rstrip() + "\n```"
    return text


def convert(content):
    meta, body = parse_frontmatter(content)
    if not meta.get("name"):
        m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        if m:
            meta["name"] = m.group(1).strip().lower().replace(" ", "-")
    if not meta.get("description"):
        for line in body.splitlines():
            s = line.strip()
            if s and not s.startswith("#") and len(s) > 20:
                meta["description"] = s[:200]
                break

    fm = build_frontmatter(meta)
    fm_lines = len(fm.splitlines())
    budget = MAX_LINES - fm_lines - 1

    sections = split_sections(body)
    sorted_secs = sorted(sections, key=lambda s: sec_priority(s[0]))
    original_titles = [s[0] for s in sections]

    selected = {}
    used = 0
    for title, sec_content in sorted_secs:
        if sec_priority(title) >= 200:
            continue
        t_lines = 1 if title else 0
        c_lines = len([l for l in sec_content.splitlines() if l.strip()])
        total = t_lines + c_lines + 1
        if used + total <= budget:
            selected[title] = sec_content
            used += total
        elif used < budget - 5:
            rem = budget - used - t_lines - 2
            if rem >= 3:
                trimmed = "\n".join(sec_content.splitlines()[:rem])
                trimmed = close_open_code_blocks(trimmed)
                selected[title] = trimmed
                used += t_lines + len(trimmed.splitlines()) + 1
            break
        else:
            break

    parts = []
    for title in original_titles:
        if title in selected:
            if title:
                parts.append(title)
            parts.append(selected[title])
            parts.append("")

    body_out = "\n".join(parts).strip()
    result = fm + "\n\n" + body_out

    # Troncage final avec fermeture des blocs ouverts
    lines = result.splitlines()
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES]
        result = "\n".join(lines)
        result = close_open_code_blocks(result)
        # Si l'ajout de ``` dépasse 100, remplacer la dernière ligne
        final = result.splitlines()
        if len(final) > MAX_LINES:
            final[MAX_LINES - 1] = "```"
            result = "\n".join(final[:MAX_LINES])
    else:
        result = close_open_code_blocks(result)

    return result


def main():
    root = Path(__file__).parent.parent  # skull_skill/
    ok, fail = 0, 0

    for slug, repo, path, category in CATALOG:
        out_path = root / category / slug / "skill.md"
        print(f"  → {category}/{slug}")

        content = fetch(repo, path)
        if content is None:
            print(f"    ✗ Introuvable : {repo}/{path}")
            fail += 1
            continue

        src_lines = len(content.splitlines())
        converted = convert(content)
        final_lines = len(converted.splitlines())

        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(converted + "\n", encoding="utf-8")
        print(f"    ✓ {src_lines} → {final_lines} lignes")
        ok += 1

    print(f"\nRésultat : {ok} succès, {fail} échec(s)\n")
    return fail == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if main() else 1)
