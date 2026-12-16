#!/usr/bin/env bash
# Instala (o desinstala con --quitar) las tareas automáticas de tu usuario:
# copia de seguridad diaria, envío semanal de WhatsApp y escucha de respuestas.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
DESTINO="$HOME/.config/systemd/user"
UNIDADES=(copias.service copias.timer whatsapp-semanal.service whatsapp-semanal.timer whatsapp-escucha.service)
ACTIVAS=(copias.timer whatsapp-semanal.timer whatsapp-escucha.service)

if [[ "${1:-}" == "--quitar" ]]; then
  systemctl --user disable --now "${ACTIVAS[@]}" || true
  for u in "${UNIDADES[@]}"; do rm -f "$DESTINO/$u"; done
  systemctl --user daemon-reload
  echo "Tareas desinstaladas."; exit 0
fi

NODE="$(command -v node)" || { echo "No encuentro node" >&2; exit 1; }
[[ -x "$RAIZ/app/backend/.venv/bin/python" ]] || { echo "Falta el entorno de Python: ejecuta antes ./start.sh" >&2; exit 1; }

mkdir -p "$DESTINO"
for u in "${UNIDADES[@]}"; do
  sed -e "s|@RAIZ@|$RAIZ|g" -e "s|@NODE@|$NODE|g" "$RAIZ/scheduler/$u" > "$DESTINO/$u"
done
systemctl --user daemon-reload
systemctl --user enable --now copias.timer
systemctl --user start copias.service   # la primera copia, ya

if [[ -d "$RAIZ/.wwebjs_auth/session-leads-bot" ]]; then
  systemctl --user enable --now whatsapp-semanal.timer whatsapp-escucha.service
else
  echo "⚠ WhatsApp no está vinculado: solo se ha activado la copia de seguridad."
  echo "  Lanza un envío desde el panel, escanea el QR y vuelve a ejecutar este script."
fi
systemctl --user list-timers --no-pager
echo "Para que corran aunque no tengas sesión abierta: loginctl enable-linger $USER"
