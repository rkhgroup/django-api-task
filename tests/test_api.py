from django.urls import reverse
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from rest_framework import status

class TasksApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="password123")
        url = reverse("login")
        res = self.client.post(url, {"username": "alice", "password": "password123"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.access = res.data["access"]
        self.refresh = res.data["refresh"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

    def test_crud_flow(self):
        res = self.client.post("/api/tasks/", {"title": "Test", "description": "desc"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        tid = res.data["id"]

        res = self.client.get("/api/tasks/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(res.data["count"], 1)

        res = self.client.patch(f"/api/tasks/{tid}/", {"status": "done"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["status"], "done")

        res = self.client.get("/api/tasks/?status=done")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(res.data["count"], 1)

        res = self.client.delete(f"/api/tasks/{tid}/")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)

    def test_logout(self):
        res = self.client.post(reverse("logout"), {"refresh": self.refresh}, format="json")
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_205_RESET_CONTENT])
