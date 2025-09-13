from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BookViewSet, book_list, book_detail

router = DefaultRouter()
router.register(r'books', BookViewSet, basename='book')

urlpatterns = [
    path('api/', include(router.urls)),

    path('', book_list, name='book_list'),
    path('books/<int:pk>/', book_detail, name='book_detail'),
]
