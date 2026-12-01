"""Locust load testing scenario for the Flask observability demo application."""

from locust import HttpUser, between, task


class DemoAppUser(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(4)
    def visit_home(self):
        self.client.get("/")

    @task(1)
    def check_status(self):
        self.client.get("/api/status")

    @task(1)
    def trigger_log_demo(self):
        self.client.get("/api/log-demo")
