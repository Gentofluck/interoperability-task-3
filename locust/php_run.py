from locust import HttpUser, task, between
import random

N_VALUES = [5, 10, 15, 20, 25, 30, 35]

class PhpTest(HttpUser):
	host = "https://se.ifmo.ru"
	wait_time = between(1, 2)
	
	@task
	def test_php(self):
		n = random.choice(N_VALUES)
		self.client.get(f"/~t228350/fib/?n={n}", name=f"PHP n={n}")