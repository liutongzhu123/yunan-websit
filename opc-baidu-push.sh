#!/usr/bin/env bash
# OPC 政策站百度主动推送 · 2026-12-30
# 站点：https://opc.yunanht.com（独立验证、独立 token，不与 www 主站共用）
# 策略：从 /calc/sitemap.xml 取 56 个 URL，每天按游标推一批，约 6 天覆盖全量，之后持续轮换保持活跃。
# token 放 /etc/opc-baidu-token（权限 600），未配置时静默跳过，不污染 cron。
set -euo pipefail

SITE="https://opc.yunanht.com"
SITEMAP="${OPC_SITEMAP:-/www/wwwroot/opc-web/calc/sitemap.xml}"
TOKEN_FILE="${OPC_TOKEN_FILE:-/etc/opc-baidu-token}"
STATE="${OPC_STATE_FILE:-/var/lib/opc-baidu-push.cursor}"
LOG="${OPC_PUSH_LOG:-/var/log/opc-baidu-push.log}"
DAILY="${OPC_PUSH_DAILY:-10}"

[ -f "$SITEMAP" ] || { echo "[$(date)] sitemap 不存在：$SITEMAP"; exit 1; }
[ -f "$TOKEN_FILE" ] || { echo "[$(date)] 未配置 $TOKEN_FILE，跳过推送"; exit 0; }
TOKEN=$(head -n1 "$TOKEN_FILE" | tr -d ' \r\n')
[ -n "$TOKEN" ] || { echo "[$(date)] $TOKEN_FILE 为空，跳过推送"; exit 0; }

URLS=()
while IFS= read -r u; do URLS+=("$u"); done < <(grep -o '<loc>[^<]*' "$SITEMAP" | sed 's/^<loc>//')
N=${#URLS[@]}
[ "$N" -gt 0 ] || { echo "[$(date)] sitemap 无 URL"; exit 1; }

CUR=0
[ -f "$STATE" ] && CUR=$(cat "$STATE" 2>/dev/null || echo 0)
case "$CUR" in ''|*[!0-9]*) CUR=0;; esac
CUR=$(( CUR % N ))

BATCH=""
for ((i=0; i<DAILY; i++)); do
  idx=$(( (CUR + i) % N ))
  BATCH="${BATCH}${URLS[$idx]}"$'\n'
done

if [ "${1:-}" = "--dry-run" ]; then
  echo "站点 $SITE | sitemap URL 总数 $N | 本次游标 $CUR | 批量 $DAILY"
  printf '%s' "$BATCH"
  exit 0
fi

RESULT=$(printf '%s' "$BATCH" | curl -s --max-time 25 -H 'Content-Type:text/plain' \
  --data-binary @- "http://data.zz.baidu.com/urls?site=$SITE&token=$TOKEN")
echo "[$(date '+%F %T')] cursor=$CUR count=$DAILY result=$RESULT" >> "$LOG"
# 仅当接口确认成功才推进游标，失败下次重试同一批
if printf '%s' "$RESULT" | grep -q '"success"'; then
  mkdir -p "$(dirname "$STATE")" 2>/dev/null || true
  echo $(( (CUR + DAILY) % N )) > "$STATE"
fi
echo "$RESULT"
