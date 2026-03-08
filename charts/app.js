const D = window.DATA
const PHP = '#c0392b'
const NODE = '#2471a3'
const CFG = { responsive: true, displayModeBar: false }

const line = (name, x, y, color, opts = {}) => ({
	name,
	x,
	y,
	mode: 'lines+markers',
	line: { color, width: 2 },
	marker: { size: 3 },
	...opts,
})

const layout = (title, xTitle, yTitle, opts = {}) => ({
	title: { text: title, font: { size: 13 } },
	xaxis: { title: xTitle },
	yaxis: { title: yTitle },
	margin: { t: 36, r: 16, b: 44, l: 52 },
	...opts,
})

const vsN = (id, metric, title) => {
	const ns = D.nValues
	const php = ns.map(n => D.vegeta.php?.[n]?.[metric] ?? null)
	const node = ns.map(n => D.vegeta.node?.[n]?.[metric] ?? null)
	Plotly.newPlot(
		id,
		[
			line('PHP', ns, php, PHP),
			line('Node.js', ns, node, NODE),
		],
		layout(title, 'n', 'мс', {
			yaxis: { title: 'мс', type: 'log' }
		}),
		CFG
	)
}

vsN('avgChart', 'avg', 'Среднее (vegeta, 20 req/s)')
vsN('p95Chart', 'p95', 'p95 (vegeta, 20 req/s)')

const grid = document.getElementById('tsGrid')
for (const n of D.nValues) {
	const el = document.createElement('div')
	grid.appendChild(el)

	const phpTS = D.vegetaTS.php?.[n] ?? []
	const nodeTS = D.vegetaTS.node?.[n] ?? []
	const maxY = Math.max(...phpTS.map(r => r[1]), ...nodeTS.map(r => r[1]))

	Plotly.newPlot(
		el,
		[
			line('PHP', phpTS.map(r => r[0]), phpTS.map(r => r[1]), PHP, { marker: { size: 0 } }),
			line('Node', nodeTS.map(r => r[0]), nodeTS.map(r => r[1]), NODE, { marker: { size: 0 } }),
		],
		layout(`n = ${n}`, 'с', 'мс', {
			height: 200,
			showlegend: false,
			yaxis: { title: 'мс', type: maxY > 5000 ? 'log' : 'linear' },
			margin: { t: 28, r: 8, b: 36, l: 44 },
		}),
		CFG
	)
}

const rampUp = (id, svc, title) => {
	const h = D.locustHistory?.[svc]
	if (!h) return

	Plotly.newPlot(
		id,
		[
			{
				name: 'Avg ms',
				x: h.seconds,
				y: h.avgLatency,
				mode: 'lines',
				line: { color: svc === 'php' ? PHP : NODE, width: 2 },
			},
			{
				name: 'Users',
				x: h.seconds,
				y: h.users,
				mode: 'lines',
				line: { color: '#999', width: 1, dash: 'dot' },
				yaxis: 'y2',
			},
		],
		layout(title, 'с', 'мс', {
			yaxis2: { title: 'users', side: 'right', overlaying: 'y', showgrid: false },
			margin: { t: 36, r: 52, b: 44, l: 52 },
		}),
		CFG
	)
}

rampUp('rampPhp', 'php', 'PHP — ramp-up')
rampUp('rampNode', 'node', 'Node.js — ramp-up')

const k6RampUp = (id, svc, title) => {
	const h = D.k6TS?.[svc]
	if (!h) return

	Plotly.newPlot(
		id,
		[
			{
				name: 'Avg ms',
				x: h.seconds,
				y: h.avg,
				mode: 'lines',
				line: { color: svc === 'php' ? PHP : NODE, width: 2 },
			},
			{
				name: 'VUs',
				x: h.seconds,
				y: h.vus,
				mode: 'lines',
				line: { color: '#999', width: 1, dash: 'dot' },
				yaxis: 'y2',
			},
		],
		layout(title, 'с', 'мс', {
			yaxis2: { title: 'VUs', side: 'right', overlaying: 'y', showgrid: false },
			margin: { t: 36, r: 52, b: 44, l: 52 },
		}),
		CFG
	)
}

k6RampUp('k6Php', 'php', 'PHP — k6 ramp-up (n=25)')
k6RampUp('k6Node', 'node', 'Node.js — k6 ramp-up (n=25)')
