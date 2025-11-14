from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from .models import Book
import base64


class BookAPITest(APITestCase):

    def authenticate(self, username, password):
        credentials = f"{username}:{password}"
        encoded = base64.b64encode(credentials.encode()).decode()
        self.client.credentials(HTTP_AUTHORIZATION=f"Basic {encoded}")

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="testpass"
        )

        self.admin = User.objects.create_superuser(
            username="admin", password="adminpass"
        )

        self.book = Book.objects.create(
            title="Test Book",
            author="John Doe",
            published_date="2024-01-01",
        )

        self.list_url = reverse('book-list')
        self.detail_url = reverse('book-detail', args=[self.book.id])


    # Unauthenticated
    def test_unauthenticated_access_should_fail(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


    # GET
    def test_get_all_books(self):
        self.authenticate("testuser", "testpass")
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_single_book(self):
        self.authenticate("testuser", "testpass")
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


    # POST
    def test_create_book(self):
        self.authenticate("testuser", "testpass")
        data = {
            "title": "New Book",
            "author": "Author X",
            "published_date": "2024-02-01"
        }
        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


    # PUT
    def test_update_book(self):
        self.authenticate("testuser", "testpass")
        data = {
            "title": "Updated Title",
            "author": "Updated Author",
            "published_date": "2024-03-01"
        }
        response = self.client.put(self.detail_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


    # DELETE (Permission Tests)
    def test_delete_book_as_normal_user_forbidden(self):
        self.authenticate("testuser", "testpass")
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_book_as_admin_user(self):
        self.authenticate("admin", "adminpass")
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
