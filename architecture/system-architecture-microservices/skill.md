---
name: system-architecture-microservices
description: Guide les décisions d'architecture système. Utiliser pour choisir entre monolithe, modular monolith et microservices, concevoir des API, des gateways, des files de messages et des pipelines CI/CD.
---

# System Architecture and Microservices

## Quand utiliser

- Démarrage d'un nouveau projet ou refactoring majeur
- Choix du pattern d'architecture (monolithe vs microservices)
- Conception d'API, de gateway ou de reverse proxy
- Mise en place de CI/CD, observabilité ou déploiements progressifs

## Principe directeur : commencer simple

```
Monolithe → Modular Monolith → Microservices
```

Ne passer aux microservices que si : équipes indépendantes, besoins de scalabilité
différenciés, ou domaines métier réellement distincts.

## Choix d'architecture

| Contexte | Pattern recommandé |
|---|---|
| 1 équipe, 1 produit, démarrage | Monolithe modulaire |
| Équipes > 3, domaines distincts | Microservices |
| Performance critique, données temps réel | Event-driven + queues |
| API publique externe | API Gateway + rate limiting |

## Reverse Proxy / Gateway

```nginx
# Nginx — reverse proxy minimal
server {
    listen 443 ssl;
    server_name api.exemple.com;
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Files de messages

```
Synchrone  : REST / gRPC       → réponse immédiate requise
Asynchrone : Redis Streams,    → découplage, résilience
             RabbitMQ, Kafka   → volume élevé, replay
```

## CI/CD minimal

```yaml
# GitHub Actions
- lint → test → build → staging → production
# Règles :
# - staging obligatoire avant production
# - rollback automatique si healthcheck échoue
# - secrets via vault ou GitHub Secrets, jamais en clair
```

## Observabilité

```
Logs   → structurés JSON (application + erreurs)
Métriques → Prometheus + Grafana
Traces → OpenTelemetry (distribué)
Alertes → seuils sur erreur rate, latence p99, saturation
```

## Documentation d'architecture (ADR)

Pour chaque décision structurelle :
```markdown
# ADR-001 : Choix base de données
Contexte : ...
Décision : PostgreSQL
Raisons : transactions ACID, JSON natif, ecosystème mature
Conséquences : ...
```

## Déploiements progressifs

```
Blue/Green → basculement instantané, rollback trivial
Canary     → 5% → 25% → 100% avec monitoring entre chaque étape
Rolling    → pod par pod (Kubernetes)
```

## Règles avant toute mise en production

1. Tests unitaires + intégration passent en CI
2. Healthcheck `/health` répond 200
3. Variables d'env documentées dans `.env.example`
4. Rollback testé en staging
