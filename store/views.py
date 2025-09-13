from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator
from rest_framework import viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend

from .models import Book
from .serializers import BookSerializer
from .filters import BookFilter


# ---- DRF API ViewSet ----
class BookPagination(PageNumberPagination):
    page_size = 8

class BookViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Book.objects.select_related('author', 'category').all()
    serializer_class = BookSerializer
    pagination_class = BookPagination
    filter_backends = (DjangoFilterBackend, SearchFilter, OrderingFilter)
    filterset_class = BookFilter
    search_fields = ['title', 'author__name']          # SearchFilter: search by title or author
    ordering_fields = ['rating', 'published_date']     # OrderingFilter: rating or published_date
    ordering = ['-published_date']


# ---- Server-rendered simple frontend views ----
def book_list(request):
    qs = Book.objects.select_related('author', 'category').all()

    # Filters via query params (same params used by API filters)
    category = request.GET.get('category', '').strip()
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    author_q = request.GET.get('author', '').strip()
    search_q = request.GET.get('search', '').strip()
    ordering = request.GET.get('ordering', '')  # can be 'rating' or '-rating' or 'published_date' or '-published_date'

    if category:
        qs = qs.filter(category__name__icontains=category)
    if author_q:
        qs = qs.filter(author__name__icontains=author_q)
    if price_min:
        try:
            qs = qs.filter(price__gte=float(price_min))
        except ValueError:
            pass
    if price_max:
        try:
            qs = qs.filter(price__lte=float(price_max))
        except ValueError:
            pass
    if search_q:
        qs = qs.filter(title__icontains=search_q) | qs.filter(author__name__icontains=search_q)

    if ordering in ('rating', '-rating', 'published_date', '-published_date'):
        qs = qs.order_by(ordering)

    # Simple Django paginator for template
    page_num = request.GET.get('page', 1)
    paginator = Paginator(qs, 4)
    page = paginator.get_page(page_num)

    context = {
        'page_obj': page,
        'paginator': paginator,
        'query': request.GET,
    }
    return render(request, 'store/book_list.html', context)


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related('author', 'category'), pk=pk)
    return render(request, 'store/book_detail.html', {'book': book})
