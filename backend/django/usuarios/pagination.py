from rest_framework.pagination import PageNumberPagination


class Paginacion(PageNumberPagination):
    """?page=N&page_size=M (máx. 100), formato { count, next, previous, results }."""

    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100
