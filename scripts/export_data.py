import csv, json, re, statistics
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
N_VALUES = [5, 10, 15, 20, 25, 30, 35]


def _ms(v, u):
    return float(v) * 1000 if u == 's' else float(v)


K6_N = 25

def parse_k6():
    p = ROOT / 'k6' / 'results.txt'
    if not p.exists():
        return {}
    txt = p.read_text()
    out = {}
    for m in re.finditer(
        r'\{\s*app:(\w+),n:(\d+)\s*\}[\.\s:]+avg=([\d.]+)(m?s)\s+'
        r'min=[\d.]+(m?s)\s+med=[\d.]+(m?s)\s+max=[\d.]+(m?s)\s+'
        r'p\(90\)=[\d.]+(m?s)\s+p\(95\)=([\d.]+)(m?s)', txt
    ):
        svc, n = m.group(1), int(m.group(2))
        out.setdefault(svc, {})[n] = {
            'avg': round(_ms(m.group(3), m.group(4)), 1),
            'p95': round(_ms(m.group(9), m.group(10)), 1),
        }
    return out


def parse_k6_csv():
    p = ROOT / 'k6' / 'data.csv'
    if not p.exists():
        return {}
    dur = defaultdict(list)
    vus_by_ts = {}
    with open(p, newline='') as f:
        for row in csv.DictReader(f):
            ts = int(row['timestamp'])
            if row['metric_name'] == 'vus':
                vus_by_ts[ts] = int(float(row['metric_value']))
                continue
            if row['metric_name'] != 'http_req_duration':
                continue
            tags = row.get('extra_tags', '')
            tag_map = dict(t.split('=', 1) for t in re.split(r'[,&]', tags) if '=' in t)
            if int(tag_map.get('n', 0)) != K6_N:
                continue
            svc = tag_map.get('app')
            if not svc:
                continue
            dur[svc].append((ts, float(row['metric_value'])))

    out = {}
    for svc, rows in dur.items():
        rows.sort()
        t0 = rows[0][0]
        bkt = defaultdict(list)
        for t, v in rows:
            bkt[(t - t0)].append(v)
        seconds, avg, vus = [], [], []
        for s in sorted(bkt):
            seconds.append(s)
            avg.append(round(statistics.mean(bkt[s]), 1))
            closest = min(vus_by_ts, key=lambda k: abs(k - (t0 + s)), default=None)
            vus.append(vus_by_ts.get(closest, 0) if closest else 0)
        out[svc] = {'seconds': seconds, 'avg': avg, 'vus': vus}
    return out


def parse_vegeta():
    d = ROOT / 'vegeta' / 'data'
    summary, ts = {}, {}
    for svc in ('php', 'node'):
        summary[svc], ts[svc] = {}, {}
        for n in N_VALUES:
            p = d / f'{svc}_n{n}.csv'
            if not p.exists():
                continue
            rows = []
            with open(p) as f:
                for r in csv.reader(f):
                    try:
                        rows.append((int(r[0]), int(r[1]), int(r[2]) / 1e6))
                    except (ValueError, IndexError):
                        continue
            if not rows:
                continue

            lats = sorted(r[2] for r in rows)
            ok = sum(1 for r in rows if r[1] == 200)
            summary[svc][n] = {
                'avg': round(statistics.mean(lats), 1),
                'p95': round(lats[int(len(lats) * 0.95)], 1),
                'success': round(ok / len(rows) * 100, 1),
            }

            t0 = min(r[0] for r in rows)
            bkt = defaultdict(list)
            for t, _, l in rows:
                bkt[(t - t0) // 10**9].append(l)
            arr = []
            for s in sorted(bkt):
                b = sorted(bkt[s])
                arr.append([s,
                    round(statistics.mean(b), 1),
                    round(b[int(len(b) * 0.95)] if len(b) > 1 else b[0], 1)])
            ts[svc][n] = arr
    return summary, ts


def parse_locust():
    out = {}
    for svc, pref in [('php', 'php_stats'), ('node', 'node_stats')]:
        p = ROOT / 'locust' / f'{pref}_stats.csv'
        if not p.exists():
            continue
        out[svc] = {}
        with open(p, newline='') as f:
            for row in csv.DictReader(f):
                if row['Name'].strip() == 'Aggregated':
                    continue
                m = re.search(r'n=(\d+)', row['Name'])
                if not m:
                    continue
                n = int(m.group(1))
                out[svc][n] = {
                    'avg': round(float(row['Average Response Time']), 1),
                    'p95': round(float(row['95%']), 1),
                }
    return out


def parse_locust_history():
    out = {}
    for svc, pref in [('php', 'php_stats'), ('node', 'node_stats')]:
        p = ROOT / 'locust' / f'{pref}_stats_history.csv'
        if not p.exists():
            continue
        seconds, users, avg_lat = [], [], []
        t0 = None
        with open(p, newline='') as f:
            for row in csv.DictReader(f):
                ts = int(row['Timestamp'])
                if t0 is None:
                    t0 = ts
                uc = int(row['User Count'])
                avg = float(row['Total Average Response Time'])
                seconds.append(ts - t0)
                users.append(uc)
                avg_lat.append(round(avg, 1))
        out[svc] = {
            'seconds': seconds,
            'users': users,
            'avgLatency': avg_lat,
        }
    return out


def main():
    k6 = parse_k6()
    vs, vt = parse_vegeta()
    loc = parse_locust()
    hist = parse_locust_history()

    k6ts = parse_k6_csv()

    data = {
        'nValues': N_VALUES,
        'vegeta': vs,
        'vegetaTS': {s: {str(n): v for n, v in d.items()} for s, d in vt.items()},
        'locust': loc,
        'locustHistory': hist,
        'k6': k6,
        'k6TS': k6ts,
    }

    out = ROOT / 'charts' / 'data.js'
    out.parent.mkdir(exist_ok=True)
    out.write_text(
        'window.DATA = ' + json.dumps(data, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8'
    )
    print(f'Exported → {out}')


if __name__ == '__main__':
    main()
