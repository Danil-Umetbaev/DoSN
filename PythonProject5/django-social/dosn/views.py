from django.shortcuts import render, redirect, get_object_or_404
from .models import Profile, DoNews
from .forms import DoNewsForm
from django.db import models

from django.contrib.auth import login

from django.shortcuts import redirect, render
from django.urls import reverse
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required
# Create your views here.

def profile_list(request):
    profiles = Profile.objects.exclude(user=request.user)
    return render(request, "dosn/profile_list.html", {"profiles": profiles})


def _handle_like_repost(request, post, redirect_view, *redirect_args):
    action = request.POST.get('likerepost')

    if action == "plusLike":
        if request.user in post.likes_count.all():
            post.likes_count.remove(request.user)
        else:
            post.likes_count.add(request.user)

    elif action == "plusRepost":
        if request.user in post.repost_count.all():
            DoNews.objects.filter(user=request.user, original_post=post).delete()
            post.repost_count.remove(request.user)
        else:
            DoNews.objects.create(user=request.user, body=post.body, original_post=post, is_profile_repost=True)
            post.repost_count.add(request.user)

    return None


def _process_post_actions(request, profile=None):
    if not request.user.is_authenticated:
        return redirect('login')
    if 'follow' in request.POST:
        current_profile = request.user.profile
        action = request.POST.get("follow")
        if action == "follow":
            current_profile.follows.add(profile)
        elif action == "unfollow":
            current_profile.follows.remove(profile)
        current_profile.save()
        return redirect("dosn:profile", pk=profile.id)

    elif 'likerepost' in request.POST:
        post_id = request.POST.get('post_id')
        if post_id:
            try:
                post = DoNews.objects.get(id=post_id)
                return _handle_like_repost(
                    request,
                    post,
                    "dosn:profile",
                    profile.id if profile else request.user.profile.id
                )
            except DoNews.DoesNotExist:
                pass

    elif 'delete_post' in request.POST:
        post_id = request.POST.get('post_id')
        if post_id:
            try:
                post = DoNews.objects.get(id=post_id, user=request.user)

                # Если пост является репостом - уменьшаем счетчик у оригинала
                if post.original_post:
                    original_post = post.original_post
                    if request.user in original_post.repost_count.all():
                        original_post.repost_count.remove(request.user)
                        original_post.save()

                post.delete()
                return redirect('dosn:profile', pk=request.user.profile.id)
            except DoNews.DoesNotExist:
                pass

    return None


def profile(request, pk):
    profile = get_object_or_404(Profile, pk=pk)

    if request.method == "POST":
        response = _process_post_actions(request, profile)
        if response:
            return response

    profile_posts = DoNews.objects.filter(user=profile.user).order_by("-created_at")
    return render(request, "dosn/profile.html", {
        "profile": profile,
        "profile_posts": profile_posts
    })

@login_required
def dashboard(request):
    profile = getattr(request.user, 'profile', None)
    if not profile and request.user.is_authenticated:
        profile = Profile.objects.create(user=request.user)
    if request.method == "POST":
        if 'newDon' in request.POST:
            form = DoNewsForm(request.POST)
            if form.is_valid():
                doNews = form.save(commit=False)
                doNews.user = request.user
                doNews.save()
                return redirect("dosn:dashboard")

        response = _process_post_actions(request)
        if response:
            return response

    followedDoNews = DoNews.objects.filter(
        user__profile__in=request.user.profile.follows.all(),
        is_profile_repost=False
    ).order_by("-created_at")

    return render(request, "dosn/dashboard.html", {
        "form": DoNewsForm(),
        "donews": followedDoNews
    })
#
# def dashboard(request):
#     if not request.user.is_authenticated:
#         return redirect('login')
#
#     # Получаем или создаем профиль
#     profile, created = Profile.objects.get_or_create(user=request.user)
#
#     if request.method == "POST":
#         if 'newDon' in request.POST:
#             form = DoNewsForm(request.POST)
#             if form.is_valid():
#                 doNews = form.save(commit=False)
#                 doNews.user = request.user
#                 doNews.save()
#                 return redirect("dosn:dashboard")
#
#     # ДЕБАГ: Выведем подписки и посты в консоль
#     print("Подписки пользователя:", profile.follows.all())
#     followed_users = [follow.user for follow in profile.follows.all()]
#     print("Подписан на пользователей:", followed_users)
#
#     # Получаем новости
#     followedDoNews = DoNews.objects.filter(
#         user__in=followed_users,
#         is_profile_repost=False
#     ).order_by("-created_at")
#
#     print("Найдено новостей:", followedDoNews.count())
#
#     return render(request, "dosn/dashboard.html", {
#         "form": DoNewsForm(),
#         "donews": followedDoNews
#     })
def OneNewsView(request, pk):
    if request.method == "POST" and 'likerepost' in request.POST:
        post_id = request.POST.get('post_id')
        if post_id:
            try:
                post = DoNews.objects.get(id=post_id)
                return _handle_like_repost(request, post, "dosn:don", pk)
            except DoNews.DoesNotExist:
                pass

    donew = get_object_or_404(DoNews, pk=pk)
    return render(request, "dosn/donew.html", {'don': donew})


def sign_up(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dosn:dashboard")
    else:
        form = CustomUserCreationForm()
    return render(request, "dosn/sign_up.html", {"form": form})
