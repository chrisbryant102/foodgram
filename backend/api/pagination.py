from rest_framework.pagination import PageNumberPagination


class LimitPageNumberPagination(PageNumberPagination):
    """Пагинация с параметром limit, как в спецификации."""

    page_size = 6
    page_size_query_param = 'limit'
