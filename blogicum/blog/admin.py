# Здесь можно зарегистрировать модели в панели администратора.
# ice_cream/admin.py
from django.contrib import admin

from .models import Post, Category, Location, Comment

admin.site.empty_value_display = 'Не задано'


class PostInline(admin.StackedInline):
    model = Post
    extra = 0

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    inlines = (
        PostInline,
    )

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'text',
        'pub_date',
        'author',
        'location',
        'category',
        'is_published',
        'created_at'
    )
    list_editable = (
        'is_published',
        'category'
    )
    search_fields = ('title',)
    list_filter = ('is_published',)
    list_display_links = ('title',)

    inlines = (
        CommentInline,
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        'text',
        'author',
        'post',
        'created_at',
    )
    list_filter = (
        'created_at',
        'author',
    )
    search_fields = (
        'text',
        'author__username',
        'post__title',
    )
    date_hierarchy = "created_at"

    readonly_fields = ('created_at',)

admin.site.register(Location)
