#!/bin/sh -eu
# Обновить simulide до последнего коммита стабильной ветки upstream.
#
# Upstream не ставит теги: стабильная ветка 1.1.0 лежит в отдельном
# репозитории github.com/Arcachofo/SimuliDE_110 (ветка main), версия и номер
# сервисного выпуска записаны в SimulIDE.pro (VERSION, RELEASE). Ветка
# разработки 2.x лежит в Arcachofo/SimulIDE-dev, скрипт её не берёт.
#
# Что делает:
#  1) git fetch upstream; нет новых коммитов: сообщает и выходит;
#  2) git merge upstream/main в ветку afalina (история сохраняется);
#  3) Version, upstream_sr (sr2 и т. д.) и upstream_date (дата последнего коммита) в
#     spec, Release alt2.<sr>.<дата>, запись в changelog, коммит;
#  4) с -c ещё gear-create-tag, сборка и выкладка (../build-gear.sh).
# Запуск: ./update-sources.sh [-c]
COMMIT=0
while getopts c o; do
	case "$o" in
		c) COMMIT=1 ;;
		*) echo "usage: $0 [-c]" >&2; exit 2 ;;
	esac
done
G="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
cd "$G"
SPEC=.gear/simulide.spec
[ "$(git rev-parse --abbrev-ref HEAD)" = afalina ] || { echo "switch to branch afalina first" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "uncommitted changes, commit them first" >&2; exit 1; }

# 1) новые коммиты
git fetch -q upstream main
if git merge-base --is-ancestor FETCH_HEAD HEAD; then
	echo "already up to date ($(git log -1 --format='%h %cd' --date=short FETCH_HEAD))"
	exit 0
fi
NEW="$(git rev-parse FETCH_HEAD)"
git log --oneline "HEAD..$NEW"

# 2) слияние
git merge -q --no-edit "$NEW"

# 3) spec
V="$(sed -n 's/^VERSION *= *"\(.*\)"/\1/p' SimulIDE.pro)"
SR="$(sed -n 's/^RELEASE *= *"-*\(.*\)"/\1/p' SimulIDE.pro | tr 'A-Z' 'a-z')"
D="$(TZ=UTC git log -1 --format=%cd --date=format-local:%Y%m%d "$NEW")"
[ -n "$V" ] && [ -n "$SR" ] || { echo "no VERSION or RELEASE in SimulIDE.pro" >&2; exit 1; }
sed -i "s/^%define upstream_sr .*/%define upstream_sr $SR/; s/^%define upstream_date .*/%define upstream_date $D/
0,/^Version:.*/s//Version: $V/" "$SPEC"
add_changelog -e "- Update to upstream $V-$SR of $D." "$SPEC"
git add "$SPEC"
git commit -q -m "$V-alt2.$SR.$D"
echo "updated: $V $SR $D"

# 4) тег, сборка
if [ "$COMMIT" = 1 ]; then
	gear-create-tag
	"$G/../build-gear.sh" simulide
fi
