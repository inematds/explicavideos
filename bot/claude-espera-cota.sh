#!/usr/bin/env bash
# claude -p que ESPERA a cota em vez de falhar (Nei, 17/12/2026: "quando a cota volta não volta automático terminar os vídeos?").
# Uso (prompt no stdin, mesmos argumentos do claude):
#   printf '%s' "$txt" | bash ~/projetos/explicavideos/bot/claude-espera-cota.sh <arquivo-de-saída> --dangerously-skip-permissions --model X
# Limite de 5 h/semana da assinatura → espera COTA_ESPERA_S (20 min) e roda de novo, até COTA_TENTATIVAS (36 = 12 h).
# Qualquer outro erro sai na hora, como antes. O aviso de espera vai para o stderr (o lote manda para o rodar.log).
set -uo pipefail
out=$1; shift
prompt=$(cat)
max=${COTA_TENTATIVAS:-36}; espera=${COTA_ESPERA_S:-1200}
for i in $(seq 1 "$max"); do
  printf '%s' "$prompt" | timeout "${CLAUDE_TIMEOUT_S:-7200}" claude -p "$@" > "$out" 2>&1
  rc=$?
  tail -1 "$out" | grep -q '^RESULT:' && exit 0
  if tail -3 "$out" | grep -qiE "hit your .*limit|usage limit|limit reached|out of extra usage|resets [0-9]{1,2}(:[0-9]{2})? ?(am|pm)"; then
    echo "$(date '+%F %T') sem cota ($(tail -1 "$out" | cut -c1-120)); espera $((espera/60)) min e tenta de novo ($i/$max)" >&2
    [ "$i" -lt "$max" ] && sleep "$espera"
    continue
  fi
  exit $rc
done
echo "$(date '+%F %T') sem cota depois de $max tentativas; desisto" >&2
exit 1
