---
name: vps-security-operations
description: Sécurise et administre un VPS en production. Utiliser pour tout accès SSH, gestion des utilisateurs, pare-feu UFW, secrets, certificats TLS, Docker, sauvegardes et diagnostics d'incidents.
---

# VPS Security Operations

## Règles absolues (aucune exception)

- Ne jamais se connecter en root sur le VPS en production
- Utiliser un utilisateur dédié non-root avec sudo limité aux seules commandes nécessaires
- Clé SSH dédiée et révocable par service ; aucun mot de passe SSH
- Tout changement en production : annoncé, testé en staging, réversible
- Sauvegarder avant toute modification structurelle (base, config, certs)
- Aucun secret dans les logs, les sorties de commandes ou le chat

## SSH et accès

```bash
# Créer utilisateur dédié
useradd -m -s /bin/bash deploy && usermod -aG sudo deploy
ssh-copy-id -i ~/.ssh/deploy_key.pub deploy@VPS_IP
# /etc/ssh/sshd_config :
#   PermitRootLogin no
#   PasswordAuthentication no
#   AllowUsers deploy
systemctl restart sshd
```

## Pare-feu UFW

```bash
ufw default deny incoming && ufw default allow outgoing
ufw allow 22/tcp   # ou port SSH personnalisé
ufw allow 80/tcp && ufw allow 443/tcp
ufw enable
ufw status verbose
```

## fail2ban

```bash
apt install -y fail2ban
# /etc/fail2ban/jail.local :
#   [sshd]
#   enabled = true
#   maxretry = 3
#   bantime = 1h
systemctl enable --now fail2ban
```

## Gestion des secrets

```bash
# Variables d'env via .env non versionné
echo ".env" >> .gitignore
# Injection via docker run ou systemd EnvironmentFile=
# Rotation : révoquer l'ancienne avant d'activer la nouvelle
```

## Docker et isolation

```bash
# Jamais root dans les conteneurs
docker run --user 1000:1000 --read-only --cap-drop ALL image
# Ne jamais monter /var/run/docker.sock en production
```

## Certificats TLS

```bash
certbot --nginx -d exemple.com \
  --non-interactive --agree-tos -m admin@exemple.com
# Renouvellement automatique : systemctl status certbot.timer
```

## Sauvegardes

```bash
pg_dump -U postgres mydb > backup_$(date +%Y%m%d_%H%M).sql
# Tester la restauration en staging avant modification en production
```

## Diagnostic d'incident

```bash
journalctl -u nginx --since "1 hour ago"
ss -tlnp | grep LISTEN
df -h && free -h
top -bn1 | head -20
```

## Mises à jour système

```bash
apt update && apt upgrade -y
apt autoremove --purge -y
# Redémarrer si kernel mis à jour (vérifier /var/run/reboot-required)
```
