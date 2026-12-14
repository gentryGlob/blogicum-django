from django.utils import timezone
from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Category, Comment

from django.contrib.auth import get_user_model
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
    )

from django.http import Http404

from .forms import PostForm, CommentForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse

from django.db.models import Count

User = get_user_model()

# URLs
PROFILE = "blog:profile"
POST_DETAIL = "blog:post_detail"

# Вынесены отдельно миксин доступа только для залогиненного автора,
# а также функция для получения постов опубликованных
# из опубликованной категории и подходящего времени.
# Также вынесен миксин для пагинации, hardcoded значение.

class OnlyAuthorMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        object = self.get_object()
        return object.author == self.request.user 
    
    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        return redirect(POST_DETAIL, post_id=self.kwargs['post_id'])


class PaginatorMixin:
    paginate_by = 10


def get_posts_queryset(queryset=Post.objects.all(), filter_published=True):
    queryset = queryset.select_related(
        'category', 'author', 'location'
    ).annotate(
        comment_count=Count('comments')
    )
    if filter_published:
        queryset = queryset.filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now(),
        )
    return queryset.order_by('-pub_date')


# Все реализовано через встроенные CBV


class PostListView(PaginatorMixin, ListView):
    model = Post
    template_name = "blog/index.html"

    def get_queryset(self):
        return get_posts_queryset()

class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/detail.html'
    pk_url_kwarg = 'post_id'

    def get_object(self, queryset=None):
        post = get_object_or_404(
            Post.objects.select_related('category', 'author', 'location'),
            pk=self.kwargs[self.pk_url_kwarg],
        )
        if post.author != self.request.user and (
            not post.is_published
            or not post.category.is_published
            or post.pub_date > timezone.now()
        ):
            raise Http404
        return post

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CommentForm()
        context['comments'] = self.object.comments.select_related('author')
        return context


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            PROFILE,
            kwargs={'username': self.request.user.username},
        )

class PostUpdateView(OnlyAuthorMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def get_success_url(self):
        return reverse(
            POST_DETAIL,
            kwargs={'post_id': self.kwargs['post_id']},
        )


class PostDeleteView(OnlyAuthorMixin, DeleteView):
    model = Post
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = PostForm(instance=self.object)
        return context
    
    def get_success_url(self):
        return reverse(
            PROFILE,
            kwargs={'username': self.request.user.username},
        )


class CategoryPostsListView(PaginatorMixin, ListView):
    model = Post
    template_name = 'blog/category.html'

    def get_queryset(self):
        self.category = get_object_or_404(
            Category,
            slug=self.kwargs['category_slug'],
            is_published=True,
        )
        return get_posts_queryset(
            Post.objects.filter(category=self.category)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        return context

class ProfileListView(PaginatorMixin, ListView):
    model = Post
    template_name = "blog/profile.html"

    def get_profile_user(self):
        return get_object_or_404(User, username=self.kwargs["username"])

    def get_queryset(self):
        self.profile = get_object_or_404(
            User,
            username=self.kwargs['username'],
        )
        return get_posts_queryset(
            queryset=Post.objects.filter(author=self.profile),
            filter_published=(self.request.user != self.profile),
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = self.get_profile_user()
        return context

    
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    fields = ('first_name', 'last_name', 'username', 'email')
    template_name = 'blog/user.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse(
            PROFILE,
            kwargs={'username': self.request.user.username},
        )


class CommentCreateView(LoginRequiredMixin, CreateView):
    model = Comment
    form_class = CommentForm

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.post = get_object_or_404(
            Post,
            pk=self.kwargs['post_id'],
        )
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            POST_DETAIL,
            kwargs={'post_id': self.kwargs['post_id']},
        )

class CommentUpdateView(OnlyAuthorMixin, UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'

    def get_success_url(self):
        return reverse(
            POST_DETAIL,
            kwargs={'post_id': self.kwargs['post_id']},
        )
    
class CommentDeleteView(OnlyAuthorMixin, DeleteView):
    model = Comment
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'

    def get_success_url(self):
        return reverse(
            POST_DETAIL,
            kwargs={'post_id': self.kwargs['post_id']},
        )
