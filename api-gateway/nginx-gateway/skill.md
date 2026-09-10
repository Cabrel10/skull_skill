---
name: nginx-gateway
description: Configure Nginx comme reverse proxy, gateway et terminateur TLS. Utiliser pour exposer des services, router le trafic, gérer les certificats SSL et appliquer du rate limiting.
---

# Nginx Gateway and Reverse Proxy

## Quand utiliser

- Exposer un service backend derrière un proxy sécurisé
- Gérer des certificats TLS avec Certbot
- Appliquer du rate limiting ou du routage par chemin
- Load balancing entre plusieurs instances

## Installation

```bash
apt install -y nginx
systemctl enable --now nginx
# Test de config avant reload
nginx -t && systemctl reload nginx
```

## Reverse proxy HTTPS minimal

```nginx
# /etc/nginx/sites-available/api.exemple.com
server {
    listen 80;
    server_name api.exemple.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.exemple.com;

    ssl_certificate     /etc/letsencrypt/live/api.exemple.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.exemple.com/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;

    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header Strict-Transport-Security "max-age=31536000" always;

    location / {
        proxy_pass         http://127.0.0.1:3000;
        proxy_set_header   Host $host;
        proxy_set_header   X-Real-IP $remote_addr;
        proxy_set_header   X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
    }
}
```

## Rate limiting

```nginx
# Dans nginx.conf (section http)
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;

# Dans le bloc location
location /api/ {
    limit_req zone=api burst=20 nodelay;
    proxy_pass http://127.0.0.1:3000;
}
```

## Load balancing

```nginx
upstream backend {
    least_conn;
    server 127.0.0.1:3001;
    server 127.0.0.1:3002;
    server 127.0.0.1:3003;
}

location / {
    proxy_pass http://backend;
}
```

## Certbot TLS

```bash
certbot --nginx -d exemple.com -d api.exemple.com \
  --non-interactive --agree-tos -m admin@exemple.com
# Vérifier renouvellement automatique
systemctl status certbot.timer
certbot renew --dry-run
```

## Règles

- `nginx -t` obligatoire avant tout `systemctl reload nginx`
- Ne jamais désactiver TLS en production (`ssl_protocols` explicite)
- Logs access + error dans `/var/log/nginx/` — rotation automatique
- Un fichier de config par vhost dans `sites-available/`, symlink dans `sites-enabled/`
