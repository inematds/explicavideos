#!/usr/bin/env bash
# Fase `entrega` do /explicavideo no inemaccbot (22/10/2026): render v2 de cada formato pedido → som → QA → publica
# no(s) canal(is) do pedido (yt-pubx) → link no inemaytbot → arquivo no bot v3 → BOT-FIM.md.
# Mesma cadeia e publicação da Thwaites (cadeia.sh + publica.sh, 21/10/2026).
# Uso: bot/entrega.sh <pasta-do-bot>   · última linha "fim: <BOT-FIM.md>" ou "erro: …" e sai 1.
set -uo pipefail
export PATH="$HOME/.npm-global/bin:$HOME/.local/bin:$PATH" DISPLAY="${DISPLAY:-:99}"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
B=$(realpath "${1:?uso: entrega.sh <pasta-do-bot>}")
EV=${EXPLICAVIDEOS:-$HOME/projetos/explicavideos}
YT=${YTPUBX:-$HOME/projetos/yt-pubx/yt-pubx}
X3=${X3_CLI:-$HOME/projetos/yt-pub-x3/yt-pub-x3}   # Nei, 18/11/2026: canal do x3 recebe pela fila dele (YouTube e redes)
BOTV3=${BOTV3:-$HOME/projetos/refazvideo/ferramentas/enviar_bot_v3.mjs}
log(){ echo "$(date +%H:%M:%S) $*"; }
fim(){ echo "erro: $*"; exit 1; }
campo(){ python3 -c "import json,sys;v=json.load(open(sys.argv[1])).get(sys.argv[2],'');print(' '.join(v) if isinstance(v,list) else v)" "$B/pedido.json" "$1"; }
ytbot(){ [ -n "${SEM_ENVIO:-}" ] && { echo "[ensaio] inemaytbot: $1"; return 0; }; python3 - "$1" <<'EOF'
import json, sys, urllib.request, urllib.parse
from pathlib import Path
tok = next(l.split("=", 1)[1].strip().strip('"') for l in (Path.home() / "projetos/yt-pub-livesx-master/config/.env").read_text().splitlines() if l.startswith("TELEGRAM_NOTIFY_BOT_TOKEN="))
chat = (Path.home() / ".config/aventurasinemavideo/telegram_chat").read_text().strip()
d = urllib.parse.urlencode({"chat_id": chat, "text": sys.argv[1], "disable_web_page_preview": "true"}).encode()
r = json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", d, timeout=60))
assert r.get("ok"), r
EOF
}

[ -s "$B/pedido.json" ] || fim "sem $B/pedido.json"
[ -f "$B/VISUAL-OK" ] || fim "a fase visual não liberou o render (sem $B/VISUAL-OK)"
ID=$(campo id); TIT=$(campo titulo); VARIANTE=$(campo variante); CTX=$(campo contexto_yt); CANAIS=$(campo canais); TRILHA=$(campo trilha); PERFIL=$(campo perfil)
[ -n "$CANAIS" ] || CANAIS=lives1
[ -n "$TRILHA" ] || TRILHA=noticia-urgente
OUT=$HOME/projetos/output/$ID; E=$OUT/entrega; mkdir -p "$E"
cp "$B"/pedido.json "$B"/roteiro-pt.json "$B"/RESUMO.md "$OUT/" 2>/dev/null
LINHAS=(); FALHAS=(); CARQ=(); [ -s "$B/yt.txt" ] && CARQ=(--contexto-arquivo "$B/yt.txt")

for cfg in "$B/v2.json" "$B/v2-916.json"; do
  [ -s "$cfg" ] || continue
  V=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['output'])" "$cfg")
  if [ "${cfg##*/}" = v2-916.json ]; then FMT=9x16; NOME=$ID-916; else FMT=16x9; NOME=$ID; fi
  F=$E/$NOME.mp4
  if [ ! -s "$F" ]; then
    log "render $FMT (≈ 20 min por 3 min de vídeo)"
    rm -f "$V/final/$ID-pt.mp4"
    systemd-run --user --scope --slice=explica.slice -p MemoryMax=16G -p MemorySwapMax=0 env EXPLICAVIDEOS_CONFIG="$cfg" \
      bash -c "cd '$EV' && engine/v2/run_lane.sh 1 && python3 engine/assemble_languages.py" > "$V/render.log" 2>&1 \
      || fim "render $FMT falhou: $(tail -3 "$V/render.log" | tr '\n' ' ' | cut -c1-300)"
    [ -s "$V/final/$ID-pt.mp4" ] || fim "render $FMT terminou sem $V/final/$ID-pt.mp4"
    if [ "$PERFIL" = aula ] && [ $FMT = 16x9 ]; then cp "$V/final/$ID-pt.mp4" "$F"; else
      (cd "$EV" && python3 engine/v2/som_viral.py "$V/final/pt-b01" "$V/final/$ID-pt.mp4" "$F" --trilha="$TRILHA" --sem-efeitos) > "$V/som.log" 2>&1 \
        || fim "som $FMT falhou: $(tail -2 "$V/som.log" | tr '\n' ' ')"
    fi
  fi
  # 2.27.11: o relatório do build tira rosto/mapa/vfull da conta da área lisa (> 50% do 16:9 reprova)
  QA=0; REL=(); [ -s "$V/verification/build-v2-pt-b01.json" ] && REL=(--relatorio="$V/verification/build-v2-pt-b01.json")
  # Nei 26/11/2026: formato já publicado (ou já na fila do x3) em todos os canais não passa de novo pelo QA nem manda 🔵
  # (25/11: a retentativa do 9:16 refazia a entrega do 16:9 já no ar e mandava "publicado igual" falso no v3)
  JA=1; for C in $CANAIS; do [ -s "$OUT/youtube-$C-$FMT.txt" ] || { [ -n "${X3_FILA:-}" ] && [ -s "$OUT/x3-item-$C-$FMT.txt" ]; } || JA=; done
  # Nei 01/12/2026 (trava): só pula se o QA anterior deste arquivo APROVOU (ok ou aceito_pela_regra). O 1744 (Astra) estava
  # na fila desde 18/11 com QA nota 5 e foi ao v3 sem QA nenhum. A fila não duplica: o x3-item segura o reenvio.
  [ -n "$JA" ] && ! python3 -c "import json,sys;q=json.load(open(sys.argv[1]));sys.exit(0 if q.get('ok') or q.get('aceito_pela_regra') else 1)" "$F.qa.json" 2>/dev/null \
    && { log "$FMT já na fila/publicado, mas o QA anterior não aprovou — rodo o QA de novo"; JA=; }
  [ -n "$JA" ] && log "$FMT já publicado/na fila em $CANAIS — pulo o QA (QA anterior aprovou)"
  if [ -z "$JA" ] && { [ "$PERFIL" != aula ] || [ $FMT = 9x16 ]; }; then
    (cd "$EV" && python3 engine/v2/qa_viral.py "$F" --saida="$V/verification" --pasta="$OUT" "${REL[@]}") > "$V/qa.log" 2>&1; QA=$?; fi
  # Nei 21/11/2026 (vale para TODA produção): QA técnico ok + nota do apelo ≥ 6 (acima de 5) na 3ª tentativa em diante
  # sai igual, avisa o v3 (🔵) e registra em wifi/revisor-falhas.md. Tentativa = reprovações do apelo contadas em
  # $OUT/qa-tentativas.txt (ou QA_TENTATIVA, se o chamador contar e for maior). Desligar: QA_ACEITA_NOTA_MIN=99.
  if [ $QA != 0 ] && grep -q "qa técnico: APROVADO" "$V/qa.log" 2>/dev/null; then
    CT=$(cat "$OUT/qa-tentativas.txt" 2>/dev/null || echo 0); CT=$((CT+1)); echo "$CT" > "$OUT/qa-tentativas.txt"
    TENT=$CT; [ "${QA_TENTATIVA:-0}" -gt "$TENT" ] && TENT=$QA_TENTATIVA
    MINN=${QA_ACEITA_NOTA_MIN:-6}; DESDE=${QA_ACEITA_A_PARTIR:-3}
    NOTA=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('viral',{}).get('nota',0))" "$F.qa.json" 2>/dev/null || echo 0)
    if [ "$TENT" -ge "$DESDE" ] && [ "${NOTA:-0}" -ge "$MINN" ]; then
      MOT=$(grep -o "REPROVADO no apelo:.*" "$V/qa.log" | cut -c1-250)
      log "$FMT: QA do apelo com nota $NOTA na tentativa $TENT — sai igual (regra do Nei, 21/11/2026)"
      python3 "$HOME/projetos/wifi/scripts/revisor-nota.py" registra --fluxo "${FLUXO_QA:-explicavideo}" --item "$ID" --quem revisor --veredito reprovado \
        --nota "$NOTA" --motivo "publicado igual na tentativa $TENT: $MOT" --detalhe-arquivo "$V/qa.log" \
        --correcao "aceito pela regra nota ≥ $MINN a partir da tentativa $DESDE" >/dev/null 2>&1
      bash "$HOME/projetos/wifi/scripts/avisa-v3.sh" "🔵 $ID ($FMT): QA do apelo deu nota $NOTA (precisa 7) na tentativa $TENT — publicado igual, pela regra. $MOT" >/dev/null 2>&1
      # 30/11/2026: marca o aceite no qa.json para o enviar_bot_v3 não mandar "🔴 REPROVADO… Publico assim?"
      python3 -c "import json,sys;p=sys.argv[1];d=json.load(open(p));d['aceito_pela_regra']={'nota':int(sys.argv[2]),'tentativa':int(sys.argv[3])};json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)" "$F.qa.json" "$NOTA" "$TENT" 2>/dev/null || true
      QA=0
    fi
  fi
  [ $QA = 0 ] || fim "QA reprovou o $FMT: $(tail -2 "$V/qa.log" | tr '\n' ' ' | cut -c1-300) — vídeo em $F, nada publicado"
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F" | cut -d. -f1)
  log "$FMT pronto: ${DUR}s"

  # publicação: 16:9 leva a capa como thumb; 9:16 é Short, sem thumb (Nei 07/10/2026)
  for C in $CANAIS; do
    MARCA="$OUT/youtube-$C-$FMT.txt"
    if [ -s "$MARCA" ]; then YID=$(cat "$MARCA"); else
      THUMB=(--sem-thumb); [ $FMT = 16x9 ] && THUMB=(); [ $FMT = 16x9 ] && [ -s "$OUT/media/capa.png" ] && {
        ffmpeg -v error -y -i "$OUT/media/capa.png" -vf scale=1280:720 -q:v 3 "$E/thumb.jpg" && THUMB=(--thumb "$E/thumb.jpg"); }
      if [ -n "${SEM_ENVIO:-}" ]; then echo "[ensaio] yt-pubx publicar $F --canal $C"; YID=ENSAIO; else
        PAR=(); [ -s "$B/v2.json" ] && [ -s "$B/v2-916.json" ] && PAR=(par)   # os dois formatos: o 9:16 precisa do #shorts para não repetir o título (FALHAS 07/11)
        TF=$(python3 "$EV/bot/titulo_yt.py" "$FMT" "$TIT" "${PAR[@]}") || TF=$TIT   # até 100 caracteres, frase inteira
        AVULSO=(); [ "$(campo avulso_ok)" = True ] && AVULSO=(--avulso-ok)  # só quando o Nei pediu este vídeo neste canal (pedido.json)
        # ≥ 1 h entre publicações da mesma produção (Nei 12/11/2026); INTERVALO_PUB=0 desliga
        ULT=$(cat "$OUT/.ultima-publicacao" 2>/dev/null || echo 0); FALTA=$(( ULT + ${INTERVALO_PUB:-3600} - $(date +%s) ))
        # a espera não segura a trava de render (fd 9 do nivel-serie/roda.sh): 13/11 o lives4-a dormiu 54 min com ela e parou as outras cadeias
        [ -n "${X3_FILA:-}" ] && FALTA=0   # fila do x3: quem espaça é o x3 (vigia sem prazo, Nei 18/11/2026)
        [ "$FALTA" -gt 0 ] && { log "espero ${FALTA}s antes de publicar o $FMT (1 h entre publicações)"
          T9=; [ -e /proc/$$/fd/9 ] && flock -u 9 2>/dev/null && T9=1; sleep "$FALTA"; [ -n "$T9" ] && flock 9; }
        if [ -f "$(dirname "$X3")/canais/$C.yaml" ]; then
          CAPA=(); [ $FMT = 16x9 ] && [ -s "$E/thumb.jpg" ] && CAPA=(--capa "$E/thumb.jpg")
          if [ -n "${X3_FILA:-}" ]; then   # só entra na fila; o link vem quando o x3 publicar
            ITEMX3="$OUT/x3-item-$C-$FMT.txt"
            [ -s "$ITEMX3" ] || { timeout 900 "$X3" enviar-arquivo "$F" --canal "$C" --titulo "$TF" --contexto "$CTX" "${CARQ[@]}" "${CAPA[@]}" \
              --quando fila --origem "explicavideo/$ID-$FMT" >"$OUT/publicar-$C-$FMT.log" 2>&1
              grep -o 'na fila: item [0-9]*' "$OUT/publicar-$C-$FMT.log" | grep -o '[0-9]*$' > "$ITEMX3" || rm -f "$ITEMX3"; }
          else
          timeout 2600 "$X3" enviar-arquivo "$F" --canal "$C" --titulo "$TF" --contexto "$CTX" "${CARQ[@]}" "${CAPA[@]}" \
            --quando agora --origem "explicavideo/$ID-$FMT" --esperar 2400 >"$OUT/publicar-$C-$FMT.log" 2>&1
          fi
        else
          timeout 2400 "$YT" publicar "$F" --canal "$C" --title "$TF" --contexto "$CTX" "${CARQ[@]}" "${THUMB[@]}" "${AVULSO[@]}" >"$OUT/publicar-$C-$FMT.log" 2>&1
        fi
        YID=$(grep 'Publicado:' "$OUT/publicar-$C-$FMT.log" | grep -o 'watch?v=[A-Za-z0-9_-]*\|shorts/[A-Za-z0-9_-]*' | tail -1 | sed 's#.*[=/]##')  # só upload real, nunca o aviso de "já publicado"
      fi
      [ -n "$YID" ] && [ -z "${SEM_ENVIO:-}" ] && { echo "$YID" > "$MARCA"; date +%s > "$OUT/.ultima-publicacao"; }
    fi
    if [ -n "$YID" ]; then
      U="https://www.youtube.com/watch?v=$YID"; [ $FMT = 9x16 ] && U="https://youtube.com/shorts/$YID"
      LINHAS+=("- $FMT · ${DUR}s · $C: $U")
      [ -s "$MARCA.avisado" ] || { ytbot "Publicado no $C — $TIT ($FMT, $(date +%d/%m/%Y)):
$U" && echo ok > "$MARCA.avisado"; }
    elif [ -z "${X3_FILA:-}" ] && grep -q 'na fila: item [0-9]*' "$OUT/publicar-$C-$FMT.log" 2>/dev/null; then
      # 30/11/2026: o x3 pôs na fila (janela do canal) em vez de publicar na hora — não é falha, o link vem quando sair
      grep -o 'na fila: item [0-9]*' "$OUT/publicar-$C-$FMT.log" | head -1 | grep -o '[0-9]*$' > "$OUT/x3-item-$C-$FMT.txt"
      LINHAS+=("- $FMT · ${DUR}s · $C: na fila do x3, item $(cat "$OUT/x3-item-$C-$FMT.txt") (link quando publicar)")
    elif [ -n "${X3_FILA:-}" ] && [ -s "$OUT/x3-item-$C-$FMT.txt" ]; then
      LINHAS+=("- $FMT · ${DUR}s · $C: na fila do x3, item $(cat "$OUT/x3-item-$C-$FMT.txt")")
    else
      MOT=$(grep -h -i 'erro\|error\|quota\|limit' "$OUT/publicar-$C-$FMT.log" 2>/dev/null | tail -1 | cut -c1-160)
      FALHAS+=("- $FMT · $C: NÃO publicado ($MOT)")
      ytbot "⚠ NÃO publicado no $C ($TIT, $FMT): $MOT" || true
    fi
  done

  # arquivo no bot v3 (sem links; Nei 12/10/2026)
  BX=$E/$NOME-720p.mp4
  if [ $FMT = 16x9 ]; then [ -s "$BX" ] || ffmpeg -v error -y -i "$F" -vf scale=1280:720 -c:v libx264 -b:v 850k -maxrate 1100k -bufsize 2200k -c:a aac -b:a 96k -movflags +faststart "$BX"
  else BX=$E/$NOME-720p.mp4  # 9:16 cheio passa de 49 MB (limite do bot API) — acelera-1milhao, 23/10/2026
    [ -s "$BX" ] || ffmpeg -v error -y -i "$F" -vf scale=720:1280 -c:v libx264 -b:v 1100k -maxrate 1400k -bufsize 2800k -c:a aac -b:a 96k -movflags +faststart "$BX"; fi
  if [ -n "${SEM_ENVIO:-}" ]; then echo "[ensaio] bot v3: $BX"; elif [ -n "${SEM_V3:-}" ]; then echo "bot v3: pulado (SEM_V3; publicação direta = só mensagem azul, Nei 01/11/2026)"; elif [ ! -s "$BX.envio-v3.json" ]; then
    node "$BOTV3" "$BX" "$TIT · explicavideo $FMT · ${DUR}s · ${VARIANTE:-com avatar} · $CANAIS" >> "$OUT/bot.log" 2>&1 || FALHAS+=("- $FMT: bot v3 falhou (ver $OUT/bot.log)")
  fi
  [ -s "$BX.envio-v3.json" ] && LINHAS+=("  $(python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print('bot',d.get('bot') or 'v3','msg',d['message_id'])" "$BX.envio-v3.json")")
done

[ ${#LINHAS[@]} -gt 0 ] || [ ${#FALHAS[@]} -gt 0 ] || fim "nenhum formato para entregar (sem v2.json nem v2-916.json em $B)"
{
  if [ ${#FALHAS[@]} -gt 0 ]; then echo "Falhou em parte: explicavideo $TIT"; else echo "Terminei: explicavideo $TIT"; fi
  echo; printf '%s\n' "${LINHAS[@]}" "${FALHAS[@]}"
  echo; echo "Arquivos: $E"
  echo "Links também no inemaytbot."
} > "$B/BOT-FIM.md"
cp "$B/BOT-FIM.md" "$OUT/"
echo "pasta: $B"
echo "fim: $B/BOT-FIM.md"
