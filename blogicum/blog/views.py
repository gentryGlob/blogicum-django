from django.utils import timezone
from django.shortcuts import render, get_object_or_404
from .models import Post, Category


def index(request):
    post_list = Post.objects.filter(is_published=True,
                                    category__is_published=True,
                                    pub_date__lt=timezone.now()).order_by(
                                        '-created_at')[:5]
    return render(request, 'blog/index.html', {'post_list': post_list})


def post_detail(request, id):
    post = get_object_or_404(Post,
                             pk=id,
                             is_published=True,
                             category__is_published=True,
                             pub_date__lt=timezone.now())
    return render(request, 'blog/detail.html', {'post': post})


def category_posts(request, category_slug):
    category = get_object_or_404(Category,
                                 slug=category_slug,
                                 is_published=True)
    post_list = Post.objects.filter(category=category,
                                    is_published=True,
                                    pub_date__lt=timezone.now())
    return render(request, 'blog/category.html',
                  {'category': category,
                   'post_list': post_list})
