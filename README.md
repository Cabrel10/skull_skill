# skull_skill — Skills Manus

Collection de **24 skills** prêts à l'emploi pour [Manus](https://manus.im), organisés par domaine.

Chaque fichier `skill.md` respecte les contraintes Manus :
- nom exact **`skill.md`** (minuscule)
- maximum **100 lignes**
- frontmatter YAML avec `name` et `description`

Sources : dépôts MIT / Apache-2.0 (addyosmani, MLOps-Courses, agiprolabs, Jeffallan, samber, eduardo-sl, jdubois).

---

## Arborescence

```
skull_skill/
├── security/              # Sécurité et DevSecOps
│   ├── vps-security-operations/     ← socle VPS (custom)
│   ├── security-and-hardening/      ← OWASP, input validation
│   ├── ci-cd-and-automation/        ← pipelines CI/CD
│   └── secure-code-guardian/        ← revue de code sécurisé
│
├── architecture/          # Architecture système
│   ├── system-architecture-microservices/  ← choix d'archi (custom)
│   ├── microservices-architect/
│   ├── architecture-designer/
│   └── java-architect/
│
├── api-gateway/           # API, Gateway, Observabilité
│   ├── nginx-gateway/               ← reverse proxy TLS (custom)
│   ├── api-and-interface-design/    ← contrats REST/GraphQL
│   └── observability/               ← logs, métriques, traces
│
├── mlops/                 # Machine Learning et MLOps
│   ├── mlops-automation/
│   ├── mlops-validation/
│   ├── mlops-observability/
│   └── mlops-industrialization/
│
├── trading/               # Trading quantitatif
│   ├── risk-management/
│   ├── strategy-framework/
│   └── walk-forward-validation/
│
├── golang/                # Go
│   ├── golang-concurrency/
│   ├── golang-context/
│   ├── golang-testing/
│   └── golang-pro/
│
├── python-java/           # Python et Java
│   ├── python-development/          ← FastAPI, packaging (custom)
│   └── spring-boot-engineer/
│
├── validate_skills.py     ← validation automatique
└── tools/
    └── build_all_skills.py ← pipeline de conversion depuis GitHub
```

---

## Intégration dans Manus

1. Dans Manus, aller dans **Skills → Ajouter un skill**
2. Uploader le fichier `skill.md` du dossier correspondant
3. Ou pointer directement sur ce dépôt GitHub

### Ordre d'activation recommandé

**Socle commun (tous projets)**
1. `security/vps-security-operations`
2. `architecture/system-architecture-microservices`
3. `api-gateway/nginx-gateway`
4. `security/security-and-hardening`
5. `api-gateway/api-and-interface-design`

**Par projet selon les technologies utilisées**

| Besoin | Skill à activer |
|---|---|
| MLOps / ML | `mlops/mlops-*` |
| Trading quantitatif | `trading/risk-management` + `strategy-framework` |
| Go | `golang/golang-concurrency` + `golang-pro` |
| Java / Spring | `python-java/spring-boot-engineer` |
| Python / FastAPI | `python-java/python-development` |
| CI/CD | `security/ci-cd-and-automation` |

---

## Validation

```bash
python3 validate_skills.py .
```

Vérifie le nommage, la longueur (≤100 lignes) et le frontmatter YAML de tous les fichiers.

## Reconstruction depuis les sources GitHub

```bash
python3 tools/build_all_skills.py
```

Télécharge les SKILL.md originaux, les convertit au format Manus et les place dans les bons dossiers.

---

## Licences

Tous les skills dérivés de dépôts tiers sont sous licence **MIT** ou **Apache-2.0**.
Les skills custom (`vps-security-operations`, `system-architecture-microservices`, `nginx-gateway`, `python-development`) sont créés pour ce projet.
