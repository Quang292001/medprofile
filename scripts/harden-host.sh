#!/usr/bin/env bash
# Example firewall + SSH hardening for an Ubuntu/Debian server. READ before running; run as root.
set -euo pipefail
apt-get install -y ufw fail2ban
ufw default deny incoming
ufw default allow outgoing
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
# Ollama (11434) and Postgres (5432) are intentionally NOT opened.
ufw --force enable
systemctl enable --now fail2ban
echo "Next: set PasswordAuthentication no and PermitRootLogin no in /etc/ssh/sshd_config, then reload sshd."
