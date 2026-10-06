from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.models import Group
from django.db.models import Count
from django.utils.safestring import mark_safe

from recipes.models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                            ShoppingCart, Subscription, Tag, User)


class RelatedExistsFilter(admin.SimpleListFilter):
    """Фильтр «есть / нет» связанных записей."""

    related_name = None
    LOOKUPS = (('yes', 'Да'), ('no', 'Нет'))

    def lookups(self, request, model_admin):
        return self.LOOKUPS

    def queryset(self, request, objects):
        if self.value() == 'yes':
            return objects.filter(
                **{f'{self.related_name}__isnull': False}
            ).distinct()
        if self.value() == 'no':
            return objects.filter(**{f'{self.related_name}__isnull': True})
        return objects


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


class InRecipesFilter(RelatedExistsFilter):
    title = 'Есть в рецептах'
    parameter_name = 'in_recipes'
    related_name = 'recipes'


class CookingTimeFilter(admin.SimpleListFilter):
    """Время готовки: три группы с порогами по текущим рецептам."""

    title = 'Время готовки'
    parameter_name = 'cooking_time'
    ranges = {}

    def lookups(self, request, model_admin):
        recipes = model_admin.get_queryset(request)
        times = list(
            recipes.order_by('cooking_time')
            .values_list('cooking_time', flat=True)
            .distinct()
        )
        if len(times) < 3:
            return ()
        fast = times[len(times) // 3]
        medium = times[len(times) * 2 // 3]
        self.ranges = {
            'fast': (
                f'быстрее {fast} мин', {'cooking_time__lt': fast}
            ),
            'medium': (
                f'быстрее {medium} мин',
                {'cooking_time__range': (fast, medium - 1)},
            ),
            'long': ('долго', {'cooking_time__gte': medium}),
        }
        return [
            (key, f'{label} ({recipes.filter(**lookup).count()})')
            for key, (label, lookup) in self.ranges.items()
        ]

    def queryset(self, request, recipes):
        if self.value() in self.ranges:
            return recipes.filter(**self.ranges[self.value()][1])
        return recipes


class RecipesCountMixin:
    """Показ числа рецептов."""

    list_display = ('recipes_count',)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            recipes_total=Count('recipes', distinct=True)
        )

    @admin.display(description='Рецептов', ordering='recipes_total')
    def recipes_count(self, obj):
        return obj.recipes_total


@admin.register(User)
class UserAdmin(RecipesCountMixin, DjangoUserAdmin):
    list_display = (
        'id', 'username', 'full_name', 'email', 'avatar_preview',
        *RecipesCountMixin.list_display,
        'subscriptions_count', 'followers_count',
    )
    search_fields = ('email', 'username', 'first_name', 'last_name')
    list_filter = (
        HasRecipesFilter, HasSubscriptionsFilter, HasFollowersFilter,
    )
    fieldsets = DjangoUserAdmin.fieldsets + (
        ('Аватар', {'fields': ('avatar', 'avatar_preview')}),
    )
    readonly_fields = ('avatar_preview',)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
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


@admin.register(Tag)
class TagAdmin(RecipesCountMixin, admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', *RecipesCountMixin.list_display)
    search_fields = ('name', 'slug')


@admin.register(Ingredient)
class IngredientAdmin(RecipesCountMixin, admin.ModelAdmin):
    list_display = (
        'id', 'name', 'measurement_unit', *RecipesCountMixin.list_display
    )
    search_fields = ('name', 'measurement_unit')
    list_filter = ('measurement_unit', InRecipesFilter)


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1
    min_num = 1
    autocomplete_fields = ('ingredient',)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'name', 'cooking_time_display', 'author', 'tags_list',
        'products_list', 'image_preview', 'favorites_count',
    )
    search_fields = (
        'name', 'author__username', 'author__email',
        'tags__name', 'ingredients__name',
    )
    list_filter = ('tags', 'author', CookingTimeFilter)
    filter_horizontal = ('tags',)
    fields = (
        'name', 'author', 'text', 'cooking_time', 'tags',
        ('image', 'image_preview'), 'favorites_count',
    )
    readonly_fields = ('favorites_count', 'image_preview')
    inlines = (RecipeIngredientInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'author'
        ).prefetch_related(
            'tags', 'recipe_ingredients__ingredient'
        ).annotate(favorites_total=Count('favorites', distinct=True))

    @admin.display(
        description=mark_safe('Время<br>(мин)'), ordering='cooking_time'
    )
    def cooking_time_display(self, recipe):
        return recipe.cooking_time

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


@admin.register(RecipeIngredient)
class RecipeIngredientAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipe', 'ingredient', 'amount')
    search_fields = ('recipe__name', 'ingredient__name')
    autocomplete_fields = ('ingredient',)


@admin.register(Favorite, ShoppingCart)
class UserRecipeAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'recipe')
    search_fields = ('user__username', 'recipe__name')


admin.site.unregister(Group)
