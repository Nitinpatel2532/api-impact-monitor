from rest_framework.pagination import PageNumberPagination


class HistoryPagination(PageNumberPagination):
    """History grows with every check, so it is sent in pages."""

    page_size = 50
