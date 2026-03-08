#!/usr/bin/env bash
set -euo pipefail

N_VALUES=(5 10 15 20 25 30 35)

URL_PHP="https://se.ifmo.ru/~t228350/fib/"
URL_NODE="https://d5d66jnup3jc4l3m64r8.apigw.yandexcloud.net/"

DURATION="30s"
RATE="20/s"

DATA_DIR="$(dirname "$0")/data"
mkdir -p "$DATA_DIR"

for n in "${N_VALUES[@]}"; do
	for service in php node; do
		if [[ "$service" == "php" ]]; then
			url="${URL_PHP}?n=${n}"
		else
			url="${URL_NODE}?n=${n}"
		fi

		bin="$DATA_DIR/${service}_n${n}.bin"
		csv="$DATA_DIR/${service}_n${n}.csv"

		echo "=== vegeta: service=${service}, n=${n} ==="
		echo "GET ${url}" | vegeta attack -duration="${DURATION}" -rate="${RATE}" > "$bin"
		vegeta report < "$bin"
		vegeta encode --to csv < "$bin" > "$csv"
		echo
	done
done

echo "=== Done. Binary + CSV saved to ${DATA_DIR}/ ==="
