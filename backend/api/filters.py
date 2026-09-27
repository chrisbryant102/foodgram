from django_filters import rest_framework as filters

from recipes.models import Ingredient, Recipe, Tag


class IngredientFilter(filters.FilterSet):
    """Поиск ингредиента по началу названия."""

    name = filters.CharFilter(lookup_expr='istartswith')

    class Meta:
        model = Ingredient
        fields = ('name',)


class RecipeFilter(filters.FilterSet):
    """Фильтры рецептов из спецификации."""

    tags = filters.ModelMultipleChoiceFilter(
        field_name='tags__slug',
        to_field_name='slug',
        queryset=Tag.objects.all(),
    )
    is_favorited = filters.NumberFilter(method='filter_is_favorited')
    is_in_shopping_cart = filters.NumberFilter(
        method='filter_is_in_shopping_cart'
    )

    class Meta:
        model = Recipe
        fields = ('author', 'tags', 'is_favorited', 'is_in_shopping_cart')

    def _filter_by_user(self, queryset, value, lookup):
        user = self.request.user
        if value and user.is_authenticated:
            return queryset.filter(**{lookup: user})
        return queryset

    def filter_is_favorited(self, queryset, name, value):
        return self._filter_by_user(queryset, value, 'favorites__user')

    def filter_is_in_shopping_cart(self, queryset, name, value):
        return self._filter_by_user(
            queryset, value, 'shopping_carts__user'
        )
