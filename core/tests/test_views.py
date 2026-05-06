import json

from django.test import TestCase, Client
from django.urls import reverse


class IndexViewTests(TestCase):
    def test_get_returns_form(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Consultar")

    def test_post_free_case(self):
        response = self.client.post(
            reverse("index"),
            {"plate": "PBA1233", "date": "2026-05-04", "time": "12:00"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sí puede circular")

    def test_post_restricted_case(self):
        response = self.client.post(
            reverse("index"),
            {"plate": "PBA1231", "date": "2026-05-04", "time": "08:00"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No puede circular")


class ApiCheckViewTests(TestCase):
    def test_post_valid_json(self):
        response = self.client.post(
            reverse("api_check"),
            data=json.dumps({"plate": "PBA1231", "date": "2026-05-04", "time": "08:00"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertFalse(data["can_circulate"])
        self.assertIn("restringido", data["reason"])

    def test_post_invalid_method(self):
        response = self.client.get(reverse("api_check"))
        self.assertEqual(response.status_code, 405)

    def test_post_invalid_json(self):
        response = self.client.post(
            reverse("api_check"),
            data="not json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_post_validation_errors(self):
        response = self.client.post(
            reverse("api_check"),
            data=json.dumps({"plate": "", "date": "", "time": ""}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("errors", response.json())
