import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
	stages: [
		{ duration: '30s', target: 5 },
		{ duration: '3m', target: 50 },
		{ duration: '30s', target: 0 },
	],
	thresholds: {
		'http_req_duration{app:php,n:5}': ['p(95)<300'],
		'http_req_duration{app:php,n:10}': ['p(95)<400'],
		'http_req_duration{app:php,n:15}': ['p(95)<500'],
		'http_req_duration{app:php,n:20}': ['p(95)<600'],
		'http_req_duration{app:php,n:25}': ['p(95)<700'],
		'http_req_duration{app:php,n:30}': ['p(95)<800'],
		'http_req_duration{app:php,n:35}': ['p(95)<1000'],
		
		'http_req_duration{app:node,n:5}': ['p(95)<300'],
		'http_req_duration{app:node,n:10}': ['p(95)<400'],
		'http_req_duration{app:node,n:15}': ['p(95)<500'],
		'http_req_duration{app:node,n:20}': ['p(95)<600'],
		'http_req_duration{app:node,n:25}': ['p(95)<700'],
		'http_req_duration{app:node,n:30}': ['p(95)<800'],
		'http_req_duration{app:node,n:35}': ['p(95)<1000'],
	},
};

const BASE_URLS = {
	php: 'https://se.ifmo.ru/~t228350/fib/',
	node: 'https://d5d66jnup3jc4l3m64r8.apigw.yandexcloud.net/',
};

const N_VALUES = [5, 10, 15, 20, 25, 30, 35];

export default function() 
{
	for (const n of N_VALUES) 
	{
		const phpUrl = `${BASE_URLS.php}?n=${n}`;
		const phpRes = http.get(phpUrl, { 
			tags: { app: 'php', n: String(n) } 
		});
		
		check(phpRes, {
			[`php n=${n} status 200`]: r => r.status === 200,
		});
		
		const nodeUrl = `${BASE_URLS.node}?n=${n}`;
		const nodeRes = http.get(nodeUrl, { 
			tags: { app: 'node', n: String(n) } 
		});
		
		check(nodeRes, {
			[`node n=${n} status 200`]: r => r.status === 200,
		});
		
		sleep(0.1);
	}
}
