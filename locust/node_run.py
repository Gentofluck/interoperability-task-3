from locust import HttpUser, task, between
import random

N_VALUES = [5, 10, 15, 20, 25, 30, 35]

class NodeTest(HttpUser):
	host = "https://d5d66jnup3jc4l3m64r8.apigw.yandexcloud.net"
	wait_time = between(1, 2)
	
	@task
	def test_node(self):
		n = random.choice(N_VALUES)
		self.client.get(f"/?n={n}", name=f"Node n={n}")