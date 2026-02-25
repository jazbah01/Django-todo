from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.urls import reverse
from .models import Todo

class TodoTests(TestCase):
    def test_home_shows_todos(self):
        Todo.objects.create(title="Testi todo")
        resp = self.client.get(reverse("home"))
        self.assertContains(resp, "Testi todo")

    def test_can_create_todo_via_post(self):
        resp = self.client.post(reverse("home"), {"title": "Uusi todo"}, follow=True)
        self.assertContains(resp, "Uusi todo")
        self.assertEqual(Todo.objects.count(), 1)