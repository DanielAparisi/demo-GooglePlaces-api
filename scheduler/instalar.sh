#!/usr/bin/env bash
# Instala (o desinstala con --quitar) el temporizador semanal de WhatsApp para tu usuario.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
DESTINO="$HOME/.config/systemd/user"

if [[ "${1:-}" == "--quitar" ]]; then
  systemctl --user disable --now whatsapp-semanal.timer || true
  rm -f "$DESTINO"/whatsapp-semanal.{service,timer}
  systemctl --user daemon-reload
  echo "Temporizador desinstalado."; exit 0
fi

NODE="$(command -v node)" || { echo "No encuentro node" >&2; exit 1; }
[[ -d "$RAIZ/.wwebjs_auth/session-leads-bot" ]] || echo "⚠ WhatsApp no está vinculado: lanza un envío desde el panel y escanea el QR antes del primer lunes."

mkdir -p "$DESTINO"
sed -e "s|@RAIZ@|$RAIZ|" -e "s|@NODE@|$NODE|" "$RAIZ/scheduler/whatsapp-semanal.service" > "$DESTINO/whatsapp-semanal.service"
cp "$RAIZ/scheduler/whatsapp-semanal.timer" "$DESTINO/whatsapp-semanal.timer"
systemctl --user daemon-reload
systemctl --user enable --now whatsapp-semanal.timer
echo "Instalado. Próximo disparo:"; systemctl --user list-timers whatsapp-semanal.timer --no-pager
echo "Para que corra aunque no tengas sesión abierta: loginctl enable-linger $USER"
echo "Probar ya (envía de verdad): systemctl --user start whatsapp-semanal.service"
