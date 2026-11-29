from django.contrib import admin

from club.models import Coach, Match, NewsArticle, Player, Season, Trophy

admin.site.site_header = "ФК «Південний Буг» — Адміністрування"
admin.site.site_title = "ФК «Південний Буг»"
admin.site.index_title = "Панель керування клубом"


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ("name", "start_year", "end_year", "is_current")
    list_filter = ("is_current",)
    search_fields = ("name",)


@admin.register(Coach)
class CoachAdmin(admin.ModelAdmin):
    list_display = (
        "last_name",
        "first_name",
        "role",
        "license_level",
        "experience_years",
        "is_active",
    )
    list_filter = ("role", "is_active", "license_level")
    search_fields = ("first_name", "last_name", "license_level")


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = (
        "squad_number",
        "last_name",
        "first_name",
        "position",
        "matches_played",
        "goals",
        "assists",
        "is_captain",
        "is_active",
    )
    list_filter = ("position", "is_captain", "is_active")
    search_fields = ("first_name", "last_name", "squad_number")
    ordering = ("squad_number",)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = (
        "match_date",
        "season",
        "opponent",
        "is_home",
        "tournament_stage",
        "score_display",
        "status",
    )
    list_filter = ("season", "status", "is_home")
    search_fields = ("opponent", "stadium", "tournament_stage")
    list_select_related = ("season",)
    date_hierarchy = "match_date"

    @admin.display(description="Рахунок")
    def score_display(self, obj: Match) -> str:
        if obj.team_score is None or obj.opponent_score is None:
            return "—"
        return f"{obj.home_score}:{obj.away_score}"


@admin.register(Trophy)
class TrophyAdmin(admin.ModelAdmin):
    list_display = ("title", "competition", "year_won", "season", "head_coach")
    list_filter = ("year_won", "season", "head_coach")
    search_fields = ("title", "competition")
    list_select_related = ("season", "head_coach")


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "published_at",
        "is_published",
        "related_match",
        "featured_player",
    )
    list_filter = ("category", "is_published", "published_at")
    search_fields = ("title", "summary", "content")
    prepopulated_fields = {"slug": ("title",)}
    list_select_related = ("related_match", "featured_player")
    date_hierarchy = "published_at"
