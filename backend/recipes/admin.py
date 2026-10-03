from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.db.models import Count
from django.utils.safestring import mark_safe

from recipes.models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                            ShoppingCart, Subscription, Tag, User)


class RelatedExistsFilter(admin.SimpleListFilter):
    """Фильтр «есть / нет» связанных записей."""

    related_name = None

    def lookups(self, request, model_admin):
        return (('yes', 'Да'), ('no', 'Нет'))

    def queryset(self, request, users):
        if self.value() == 'yes':
            return users.filter(
                **{f'{self.related_name}__isnull': False}
            ).distinct()
        if self.value() == 'no':
            return users.filter(**{f'{self.related_name}__isnull': True})
        return users


class HasRecipesFilter(RelatedExistsFilter):
    title = 'Есть рецепты'
    parameter_name = 'has_recipes'
    related_name = 'recipes'


class HasSubscriptionsFilter(RelatedExistsFilter):
    title = 'Есть подписки'
    parameter_name = 'has_subscriptions'
    related_name = 'subscriptions'


class HasFollowersFilter(RelatedExistsFilter):
    title = 'Есть подписчики'
    parameter_name = 'has_followers'
    related_name = 'author_subscriptions'


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = (
        'id', 'username', 'full_name', 'email', 'avatar_preview',
        'recipes_count', 'subscriptions_count', 'followers_count',
    )
    search_fields = ('email', 'username', 'first_name', 'last_name')
    list_filter = (
        HasRecipesFilter, HasSubscriptionsFilter, HasFollowersFilter,
    )
    fieldsets = DjangoUserAdmin.fieldsets + (
        ('Аватар', {'fields': ('avatar',)}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            recipes_total=Count('recipes', distinct=True),
            subscriptions_total=Count('subscriptions', distinct=True),
            followers_total=Count('author_subscriptions', distinct=True),
        )

    @admin.display(description='ФИО')
    def full_name(self, user):
        return f'{user.first_name} {user.last_name}'

    @admin.display(description='Аватар')
    @mark_safe
    def avatar_preview(self, user):
        if user.avatar:
            return f'<img src="{user.avatar.url}" width="50" height="50">'
        return ''

    @admin.display(description='Рецептов', ordering='recipes_total')
    def recipes_count(self, user):
        return user.recipes_total

    @admin.display(description='Подписок', ordering='subscriptions_total')
    def subscriptions_count(self, user):
        return user.subscriptions_total

    @admin.display(description='Подписчиков', ordering='followers_total')
    def followers_count(self, user):
        return user.followers_total


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'author')
    search_fields = ('user__username', 'author__username')


class RecipesCountMixin:
    """Показ числа рецептов для тегов и продуктов."""

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            recipes_total=Count('recipes', distinct=True)
        )

    @admin.display(description='Рецептов', ordering='recipes_total')
    def recipes_count(self, obj):
        return obj.recipes_total


@admin.register(Tag)
class TagAdmin(RecipesCountMixin, admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'recipes_count')
    search_fields = ('name', 'slug')


@admin.register(Ingredient)
class IngredientAdmin(RecipesCountMixin, admin.ModelAdmin):
    list_display = ('id', 'name', 'measurement_unit', 'recipes_count')
    search_fields = ('name', 'measurement_unit')
    list_filter = ('measurement_unit',)


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1
    min_num = 1
    autocomplete_fields = ('ingredient',)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'name', 'cooking_time', 'author', 'tags_list',
        'products_list', 'image_preview', 'favorites_count',
    )
    search_fields = ('name', 'author__username', 'author__email')
    list_filter = ('tags', 'author')
    filter_horizontal = ('tags',)
    readonly_fields = ('favorites_count', 'image_preview')
    inlines = (RecipeIngredientInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'author'
        ).prefetch_related(
            'tags', 'recipe_ingredients__ingredient'
        ).annotate(favorites_total=Count('favorites', distinct=True))

    @admin.display(description='В избранном', ordering='favorites_total')
    def favorites_count(self, recipe):
        return recipe.favorites_total

    @admin.display(description='Теги')
    @mark_safe
    def tags_list(self, recipe):
        return '<br>'.join(tag.name for tag in recipe.tags.all())

    @admin.display(description='Продукты')
    @mark_safe
    def products_list(self, recipe):
        return '<br>'.join(
            f'{item.ingredient.name} — {item.amount} '
            f'{item.ingredient.measurement_unit}'
            for item in recipe.recipe_ingredients.all()
        )

    @admin.display(description='Картинка')
    @mark_safe
    def image_preview(self, recipe):
        if recipe.image:
            return f'<img src="{recipe.image.url}" width="80" height="60">'
        return ''


@admin.register(Favorite, ShoppingCart)
class UserRecipeAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'recipe')
    search_fields = ('user__username', 'recipe__name')
