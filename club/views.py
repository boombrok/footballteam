from django.core.paginator import Paginator
from django.db.models import Case, IntegerField, Q, Value, When
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.utils.cache import patch_vary_headers

from club.models import Coach, Match, NewsArticle, Player, Season, Trophy


def _ordered_active_coaches():
    role_order = Case(
        When(role=Coach.Role.HEAD, then=Value(1)),
        When(role=Coach.Role.ASSISTANT, then=Value(2)),
        When(role=Coach.Role.GOALKEEPER, then=Value(3)),
        When(role=Coach.Role.FITNESS, then=Value(4)),
        default=Value(5),
        output_field=IntegerField(),
    )
    return Coach.objects.filter(is_active=True).annotate(
        role_priority=role_order
    ).order_by("role_priority", "last_name")


def _is_htmx(request: HttpRequest) -> bool:
    return request.headers.get("HX-Request") == "true"


def home_view(request: HttpRequest) -> HttpResponse:
    now = timezone.now()
    next_match = (
        Match.objects.select_related("season")
        .filter(status=Match.Status.SCHEDULED, match_date__gte=now)
        .order_by("match_date")
        .first()
    )
    recent_matches = (
        Match.objects.select_related("season")
        .filter(status=Match.Status.FINISHED)
        .order_by("-match_date")[:3]
    )
    latest_news = list(
        NewsArticle.objects.select_related("related_match", "featured_player")
        .filter(is_published=True)
        .order_by("-published_at")[:3]
    )
    top_scorers = Player.objects.filter(is_active=True).order_by(
        "-goals", "-assists", "squad_number"
    )[:4]

    context = {
        "next_match": next_match,
        "recent_matches": recent_matches,
        "latest_news": latest_news,
        "top_scorers": top_scorers,
    }
    return render(request, "club/home.html", context)


def squad_list_view(request: HttpRequest) -> HttpResponse:
    position = request.GET.get("position", "").strip()
    sort = request.GET.get("sort", "number").strip()
    query = request.GET.get("q", "").strip()

    players = Player.objects.filter(is_active=True)

    if position in Player.Position.values:
        players = players.filter(position=position)
    else:
        position = ""

    if query:
        for term in query.split():
            players = players.filter(
                Q(first_name__icontains=term) | Q(last_name__icontains=term)
            )

    sort_map = {
        "number": ("squad_number",),
        "goals": ("-goals", "-assists", "squad_number"),
        "matches": ("-matches_played", "squad_number"),
    }
    if sort not in sort_map:
        sort = "number"
    players = players.order_by(*sort_map[sort])

    context = {
        "players": players,
        "selected_position": position,
        "selected_sort": sort,
        "search_query": query,
        "positions": Player.Position.choices,
    }

    if _is_htmx(request):
        response = render(request, "club/partials/player_grid.html", context)
    else:
        context["coaches"] = _ordered_active_coaches()
        response = render(request, "club/squad.html", context)

    patch_vary_headers(response, ("HX-Request",))
    return response


def player_detail_view(request: HttpRequest, pk: int) -> HttpResponse:
    player = get_object_or_404(Player, pk=pk)
    related_articles = (
        player.articles.filter(is_published=True)
        .select_related("related_match")
        .order_by("-published_at")
    )
    context = {
        "player": player,
        "related_articles": related_articles,
    }
    return render(request, "club/player_detail.html", context)


def match_list_view(request: HttpRequest) -> HttpResponse:
    season_param = request.GET.get("season", "").strip()
    status_param = request.GET.get("status", "all").strip()

    matches = Match.objects.select_related("season")

    if season_param.isdigit():
        matches = matches.filter(season_id=int(season_param))
    elif season_param and season_param != "all":
        matches = matches.filter(season__name=season_param)

    if status_param in Match.Status.values:
        matches = matches.filter(status=status_param)
    else:
        status_param = "all"

    if status_param == Match.Status.SCHEDULED:
        matches = matches.order_by("match_date")
    else:
        matches = matches.order_by("-match_date")

    context = {
        "matches": matches,
        "selected_season": season_param,
        "selected_status": status_param,
    }

    if _is_htmx(request):
        response = render(request, "club/partials/match_list.html", context)
    else:
        context["seasons"] = Season.objects.all()
        response = render(request, "club/matches.html", context)

    patch_vary_headers(response, ("HX-Request",))
    return response


def match_detail_view(request: HttpRequest, pk: int) -> HttpResponse:
    match = get_object_or_404(Match.objects.select_related("season"), pk=pk)
    related_articles = (
        match.articles.filter(is_published=True)
        .select_related("featured_player")
        .order_by("-published_at")
    )
    context = {
        "match": match,
        "related_articles": related_articles,
    }
    return render(request, "club/match_detail.html", context)


def news_list_view(request: HttpRequest) -> HttpResponse:
    category = request.GET.get("category", "").strip()
    articles = NewsArticle.objects.select_related(
        "related_match",
        "featured_player",
    ).filter(is_published=True)

    if category in NewsArticle.Category.values:
        articles = articles.filter(category=category)
    else:
        category = ""

    paginator = Paginator(articles, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "selected_category": category,
        "categories": NewsArticle.Category.choices,
    }

    template_name = (
        "club/partials/news_grid.html"
        if _is_htmx(request)
        else "club/news_list.html"
    )
    response = render(request, template_name, context)
    patch_vary_headers(response, ("HX-Request",))
    return response


def news_detail_view(request: HttpRequest, slug: str) -> HttpResponse:
    article = get_object_or_404(
        NewsArticle.objects.select_related(
            "related_match",
            "related_match__season",
            "featured_player",
        ),
        slug=slug,
        is_published=True,
    )
    recent_articles = (
        NewsArticle.objects.filter(is_published=True)
        .exclude(pk=article.pk)
        .order_by("-published_at")[:3]
    )
    context = {
        "article": article,
        "recent_articles": recent_articles,
    }
    return render(request, "club/news_detail.html", context)


def history_view(request: HttpRequest) -> HttpResponse:
    coaches = _ordered_active_coaches()
    trophies = Trophy.objects.select_related("season", "head_coach").all()
    context = {
        "coaches": coaches,
        "trophies": trophies,
    }
    return render(request, "club/history.html", context)
