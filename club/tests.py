from datetime import date, timedelta
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from club.models import Coach, Match, NewsArticle, Player, Season, Trophy


class ClubModelTests(TestCase):
    def setUp(self):
        self.season = Season.objects.create(
            name="2025/2026",
            start_year=2025,
            end_year=2026,
            is_current=True,
        )
        self.coach = Coach.objects.create(
            first_name="Олександр",
            last_name="Кравченко",
            role=Coach.Role.HEAD,
            experience_years=14,
            license_level="UEFA A",
        )
        self.player = Player.objects.create(
            first_name="Кирило",
            last_name="Марченко",
            squad_number=9,
            position=Player.Position.FWD,
            birth_date=date(1998, 1, 27),
            height_cm=186,
            weight_kg=81,
            matches_played=54,
            goals=24,
            assists=6,
            is_captain=False,
        )
        self.match = Match.objects.create(
            season=self.season,
            opponent="ФК «Первомайськ»",
            match_date=timezone.now() - timedelta(days=5),
            stadium="Центральний міський стадіон, верхнє поле",
            is_home=True,
            tournament_stage="12-й тур Аматорської ліги",
            team_score=2,
            opponent_score=1,
            status=Match.Status.FINISHED,
        )
        self.trophy = Trophy.objects.create(
            season=self.season,
            head_coach=self.coach,
            title="Кубок Миколаївської області",
            competition="Кубок Миколаївської області",
            year_won=2025,
        )
        self.article = NewsArticle.objects.create(
            title="Перемога у 12-му турі",
            slug="peremoha-u-12-mu-turi",
            category=NewsArticle.Category.MATCH_REPORT,
            summary="Короткий опис перемоги.",
            content="Повний текст звіту про матч.",
            published_at=timezone.now(),
            is_published=True,
            related_match=self.match,
            featured_player=self.player,
        )

    def test_models_str_representations(self):
        self.assertEqual(str(self.season), "2025/2026")
        self.assertEqual(str(self.coach), "Олександр Кравченко (Головний тренер)")
        self.assertEqual(str(self.player), "#9 Кирило Марченко")
        self.assertIn("ФК «Південний Буг» — ФК «Первомайськ»", str(self.match))
        self.assertEqual(str(self.trophy), "Кубок Миколаївської області (2025)")
        self.assertEqual(str(self.article), "Перемога у 12-му турі")

    @patch("club.models.timezone.localdate", return_value=date(2026, 6, 15))
    def test_player_age_property(self, _mock_localdate):
        older_player = Player.objects.create(
            first_name="Артем",
            last_name="Савченко",
            squad_number=4,
            position=Player.Position.DEF,
            birth_date=date(2001, 6, 14),
            height_cm=187,
            weight_kg=82,
        )
        self.assertEqual(older_player.age, 25)
        self.assertEqual(older_player.age_display, "25 років")

        birthday_today_player = Player.objects.create(
            first_name="Олег",
            last_name="Поліщук",
            squad_number=14,
            position=Player.Position.DEF,
            birth_date=date(2005, 6, 15),
            height_cm=178,
            weight_kg=73,
        )
        self.assertEqual(birthday_today_player.age, 21)
        self.assertEqual(birthday_today_player.age_display, "21 рік")

        younger_player = Player.objects.create(
            first_name="Назар",
            last_name="Павленко",
            squad_number=17,
            position=Player.Position.MID,
            birth_date=date(2001, 6, 16),
            height_cm=177,
            weight_kg=70,
        )
        self.assertEqual(younger_player.age, 24)
        self.assertEqual(younger_player.age_display, "24 роки")

    def test_match_result_helpers(self):
        self.assertEqual(self.match.result_code, "win")
        self.assertEqual(self.match.result_label, "Перемога")
        self.assertEqual(self.match.home_team, "ФК «Південний Буг»")
        self.assertEqual(self.match.away_team, "ФК «Первомайськ»")

    def test_unique_current_season_constraint(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Season.objects.create(
                    name="2026/2027",
                    start_year=2026,
                    end_year=2027,
                    is_current=True,
                )

    def test_unique_team_captain_constraint(self):
        self.player.is_captain = True
        self.player.save()

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Player.objects.create(
                    first_name="Артем",
                    last_name="Савченко",
                    squad_number=4,
                    position=Player.Position.DEF,
                    birth_date=date(1994, 7, 25),
                    height_cm=187,
                    weight_kg=82,
                    is_captain=True,
                )

    def test_finished_match_requires_scores_in_clean(self):
        unfinished_score_match = Match(
            season=self.season,
            opponent="ФК «Ольвія»",
            match_date=timezone.now(),
            stadium="Центральний міський стадіон, верхнє поле",
            tournament_stage="13-й тур Аматорської ліги",
            status=Match.Status.FINISHED,
        )
        with self.assertRaises(ValidationError):
            unfinished_score_match.full_clean()


class ClubViewsAndHtmxTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_team", stdout=StringIO())
        cls.draft_article = NewsArticle.objects.create(
            title="Секретна чернетка клубу",
            slug="sekretna-chernetka-klubu",
            category=NewsArticle.Category.CLUB_NEWS,
            summary="Цей запис не має бути видимим публічно.",
            content="Внутрішній текст чернетки.",
            published_at=timezone.now(),
            is_published=False,
        )

    def test_all_public_routes_return_200(self):
        player = Player.objects.first()
        match = Match.objects.first()
        article = NewsArticle.objects.filter(is_published=True).first()

        urls = [
            reverse("home"),
            reverse("squad_list"),
            reverse("player_detail", kwargs={"pk": player.pk}),
            reverse("match_list"),
            reverse("match_detail", kwargs={"pk": match.pk}),
            reverse("news_list"),
            reverse("news_detail", kwargs={"slug": article.slug}),
            reverse("history"),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_home_banner_contains_next_match_countdown_attribute(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-match-date=")
        self.assertNotContains(response, self.draft_article.title)

    def test_htmx_squad_filtering_sorting_and_search(self):
        response = self.client.get(
            reverse("squad_list"),
            {"position": Player.Position.GK, "sort": "matches"},
            headers={"HX-Request": "true"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "club/partials/player_grid.html")
        self.assertNotIn("<html", response.content.decode("utf-8").lower())
        self.assertContains(response, "Литвиненко")
        self.assertNotContains(response, "Марченко")

        search_response = self.client.get(
            reverse("squad_list"),
            {"q": "Марченко", "sort": "goals"},
            headers={"HX-Request": "true"},
        )
        self.assertEqual(search_response.status_code, 200)
        self.assertNotIn("<html", search_response.content.decode("utf-8").lower())
        self.assertContains(search_response, "Марченко")
        self.assertNotContains(search_response, "Литвиненко")

    def test_htmx_matches_filtering_by_season_and_status(self):
        current_season = Season.objects.get(is_current=True)
        response = self.client.get(
            reverse("match_list"),
            {"season": str(current_season.id), "status": Match.Status.SCHEDULED},
            headers={"HX-Request": "true"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "club/partials/match_list.html")
        self.assertNotIn("<html", response.content.decode("utf-8").lower())
        self.assertContains(response, "12-й тур Аматорської ліги")
        self.assertNotContains(response, "Фінал Кубка області")

        finished_response = self.client.get(
            reverse("match_list"),
            {"status": Match.Status.FINISHED},
            headers={"HX-Request": "true"},
        )
        self.assertEqual(finished_response.status_code, 200)
        self.assertContains(finished_response, "Фінал Кубка області")
        self.assertNotContains(finished_response, "12-й тур Аматорської ліги")

    def test_htmx_news_filtering_and_pagination(self):
        page1 = self.client.get(
            reverse("news_list"),
            headers={"HX-Request": "true"},
        )
        self.assertEqual(page1.status_code, 200)
        self.assertTemplateUsed(page1, "club/partials/news_grid.html")
        self.assertNotIn("<html", page1.content.decode("utf-8").lower())
        self.assertEqual(len(page1.context["page_obj"]), 6)

        page2 = self.client.get(
            reverse("news_list"),
            {"page": 2},
            headers={"HX-Request": "true"},
        )
        self.assertEqual(page2.status_code, 200)
        self.assertEqual(len(page2.context["page_obj"]), 2)

        filtered = self.client.get(
            reverse("news_list"),
            {"category": NewsArticle.Category.TRANSFER},
            headers={"HX-Request": "true"},
        )
        self.assertEqual(filtered.status_code, 200)
        self.assertNotIn("<html", filtered.content.decode("utf-8").lower())
        self.assertContains(filtered, "Ярослав Гриценко")
        self.assertNotContains(filtered, "Березнегуватим")

    def test_draft_news_is_hidden_from_public_views(self):
        list_response = self.client.get(reverse("news_list"))
        self.assertEqual(list_response.status_code, 200)
        self.assertNotContains(list_response, self.draft_article.title)

        htmx_response = self.client.get(
            reverse("news_list"),
            {"category": NewsArticle.Category.CLUB_NEWS},
            headers={"HX-Request": "true"},
        )
        self.assertEqual(htmx_response.status_code, 200)
        self.assertNotContains(htmx_response, self.draft_article.title)

        detail_response = self.client.get(
            reverse("news_detail", kwargs={"slug": self.draft_article.slug})
        )
        self.assertEqual(detail_response.status_code, 404)

    def test_htmx_list_views_include_vary_hx_request_header(self):
        for route_name in ("squad_list", "match_list", "news_list"):
            url = reverse(route_name)
            full_response = self.client.get(url)
            htmx_response = self.client.get(url, headers={"HX-Request": "true"})
            self.assertIn("HX-Request", full_response.headers.get("Vary", ""))
            self.assertIn("HX-Request", htmx_response.headers.get("Vary", ""))


class SeedTeamCommandTests(TestCase):
    def test_seed_team_is_idempotent(self):
        call_command("seed_team", stdout=StringIO())
        call_command("seed_team", stdout=StringIO())

        self.assertEqual(Season.objects.count(), 3)
        self.assertEqual(Coach.objects.count(), 4)
        self.assertEqual(Player.objects.count(), 16)
        self.assertEqual(Player.objects.filter(is_captain=True).count(), 1)
        self.assertEqual(Match.objects.count(), 12)
        self.assertEqual(Match.objects.filter(status=Match.Status.FINISHED).count(), 8)
        self.assertEqual(Match.objects.filter(status=Match.Status.SCHEDULED).count(), 4)
        self.assertEqual(Trophy.objects.count(), 4)
        self.assertEqual(NewsArticle.objects.count(), 8)

        call_command("seed_team", reset=True, stdout=StringIO())
        self.assertEqual(Player.objects.count(), 16)
        self.assertEqual(NewsArticle.objects.count(), 8)
