from django.contrib import admin
from .models import Author, Genre, Book, Rating


class RatingInline(admin.TabularInline):
    model = Rating
    extra = 0
    readonly_fields = ("user", "stars", "created_at")
    can_delete = False


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "birth_year")
    search_fields = ("name", "country")
    list_filter = ("country",)


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "year", "isbn")
    search_fields = ("title", "author__name", "isbn")
    list_filter = ("author", "genres", "year")
    inlines = [RatingInline]


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("book", "user", "stars", "created_at")
    list_filter = ("stars", "created_at")
    search_fields = ("book__title", "user__username")
