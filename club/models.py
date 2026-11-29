from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone


CLUB_NAME = "ФК «Південний Буг»"


class Season(models.Model):
    name = models.CharField("Назва сезону", max_length=20, unique=True)
    start_year = models.PositiveSmallIntegerField("Рік початку")
    end_year = models.PositiveSmallIntegerField("Рік завершення")
    is_current = models.BooleanField("Поточний сезон", default=False)

    class Meta:
        db_table = "seasons"
        verbose_name = "Сезон"
        verbose_name_plural = "Сезони"
        ordering = ["-start_year"]
        constraints = [
            models.UniqueConstraint(
                fields=["is_current"],
                condition=models.Q(is_current=True),
                name="unique_current_season",
                violation_error_message="Лише один сезон може бути позначений як поточний.",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Coach(models.Model):
    class Role(models.TextChoices):
        HEAD = "head", "Головний тренер"
        ASSISTANT = "assistant", "Асистент тренера"
        GOALKEEPER = "goalkeeper", "Тренер воротарів"
        FITNESS = "fitness", "Тренер із фізпідготовки"

    first_name = models.CharField("Ім'я", max_length=60)
    last_name = models.CharField("Прізвище", max_length=60)
    role = models.CharField("Посада", max_length=30, choices=Role.choices)
    experience_years = models.PositiveSmallIntegerField("Досвід (років)")
    license_level = models.CharField("Ліцензія", max_length=40)
    bio = models.TextField("Біографія", blank=True)
    photo = models.ImageField("Фото", upload_to="coaches/", blank=True, null=True)
    is_active = models.BooleanField("Активний", default=True)

    class Meta:
        db_table = "coaches"
        verbose_name = "Тренер"
        verbose_name_plural = "Тренери"
        ordering = ["last_name", "first_name"]

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __str__(self) -> str:
        return f"{self.full_name} ({self.get_role_display()})"


class Player(models.Model):
    class Position(models.TextChoices):
        GK = "GK", "Воротар"
        DEF = "DEF", "Захисник"
        MID = "MID", "Півзахисник"
        FWD = "FWD", "Нападник"

    first_name = models.CharField("Ім'я", max_length=60)
    last_name = models.CharField("Прізвище", max_length=60)
    squad_number = models.PositiveSmallIntegerField("Ігровий номер", unique=True)
    position = models.CharField("Позиція", max_length=10, choices=Position.choices)
    birth_date = models.DateField("Дата народження")
    height_cm = models.PositiveSmallIntegerField("Зріст (см)")
    weight_kg = models.PositiveSmallIntegerField("Вага (кг)")
    matches_played = models.PositiveIntegerField("Зіграні матчі", default=0)
    goals = models.PositiveIntegerField("Голи", default=0)
    assists = models.PositiveIntegerField("Асисти", default=0)
    yellow_cards = models.PositiveSmallIntegerField("Жовті картки", default=0)
    red_cards = models.PositiveSmallIntegerField("Червоні картки", default=0)
    bio = models.TextField("Біографія", blank=True)
    photo = models.ImageField("Фото", upload_to="players/", blank=True, null=True)
    is_captain = models.BooleanField("Капітан", default=False)
    is_active = models.BooleanField("Активний", default=True)

    class Meta:
        db_table = "players"
        verbose_name = "Гравець"
        verbose_name_plural = "Гравці"
        ordering = ["squad_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["is_captain"],
                condition=models.Q(is_captain=True),
                name="unique_team_captain",
                violation_error_message="У команді може бути лише один капітан.",
            ),
        ]

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self) -> int:
        today = timezone.localdate()
        had_birthday = (today.month, today.day) >= (
            self.birth_date.month,
            self.birth_date.day,
        )
        return today.year - self.birth_date.year - (0 if had_birthday else 1)

    @property
    def age_display(self) -> str:
        years = self.age
        last_two = years % 100
        last_one = years % 10
        if 11 <= last_two <= 14:
            suffix = "років"
        elif last_one == 1:
            suffix = "рік"
        elif 2 <= last_one <= 4:
            suffix = "роки"
        else:
            suffix = "років"
        return f"{years} {suffix}"

    def get_absolute_url(self) -> str:
        return reverse("player_detail", kwargs={"pk": self.pk})

    def __str__(self) -> str:
        return f"#{self.squad_number} {self.full_name}"


class Match(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Запланований"
        FINISHED = "finished", "Завершений"
        POSTPONED = "postponed", "Перенесений"

    season = models.ForeignKey(
        Season,
        on_delete=models.PROTECT,
        related_name="matches",
        verbose_name="Сезон",
    )
    opponent = models.CharField("Суперник", max_length=100)
    match_date = models.DateTimeField("Дата та час матчу")
    stadium = models.CharField("Стадіон", max_length=150)
    is_home = models.BooleanField("Домашній матч", default=True)
    tournament_stage = models.CharField("Етап турніру", max_length=100)
    team_score = models.PositiveSmallIntegerField(
        "Голи ФК «Південний Буг»",
        blank=True,
        null=True,
    )
    opponent_score = models.PositiveSmallIntegerField(
        "Голи суперника",
        blank=True,
        null=True,
    )
    status = models.CharField(
        "Статус",
        max_length=15,
        choices=Status.choices,
        default=Status.SCHEDULED,
    )
    summary = models.TextField("Огляд матчу", blank=True)

    class Meta:
        db_table = "matches"
        verbose_name = "Матч"
        verbose_name_plural = "Матчі"
        ordering = ["-match_date"]

    @property
    def home_team(self) -> str:
        return CLUB_NAME if self.is_home else self.opponent

    @property
    def away_team(self) -> str:
        return self.opponent if self.is_home else CLUB_NAME

    @property
    def home_score(self) -> int | None:
        return self.team_score if self.is_home else self.opponent_score

    @property
    def away_score(self) -> int | None:
        return self.opponent_score if self.is_home else self.team_score

    @property
    def result_code(self) -> str | None:
        if (
            self.status != self.Status.FINISHED
            or self.team_score is None
            or self.opponent_score is None
        ):
            return None
        if self.team_score > self.opponent_score:
            return "win"
        if self.team_score < self.opponent_score:
            return "loss"
        return "draw"

    @property
    def result_label(self) -> str:
        labels = {
            "win": "Перемога",
            "draw": "Нічия",
            "loss": "Поразка",
        }
        return labels.get(self.result_code or "", "")

    def clean(self) -> None:
        if self.status == self.Status.FINISHED and (
            self.team_score is None or self.opponent_score is None
        ):
            raise ValidationError(
                "Для завершеного матчу необхідно вказати рахунок обох команд."
            )

    def get_absolute_url(self) -> str:
        return reverse("match_detail", kwargs={"pk": self.pk})

    def __str__(self) -> str:
        local_dt = (
            timezone.localtime(self.match_date)
            if timezone.is_aware(self.match_date)
            else self.match_date
        )
        return f"{self.home_team} — {self.away_team} ({local_dt:%d.%m.%Y})"


class Trophy(models.Model):
    season = models.ForeignKey(
        Season,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trophies",
        verbose_name="Сезон",
    )
    head_coach = models.ForeignKey(
        Coach,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trophies",
        verbose_name="Головний тренер",
    )
    title = models.CharField("Назва трофею", max_length=150)
    competition = models.CharField("Турнір", max_length=150)
    year_won = models.PositiveSmallIntegerField("Рік здобуття")
    description = models.TextField("Опис", blank=True)
    image = models.ImageField("Зображення", upload_to="trophies/", blank=True, null=True)

    class Meta:
        db_table = "trophies"
        verbose_name = "Трофей"
        verbose_name_plural = "Трофеї"
        ordering = ["-year_won", "title"]

    def __str__(self) -> str:
        return f"{self.title} ({self.year_won})"


class NewsArticle(models.Model):
    class Category(models.TextChoices):
        MATCH_REPORT = "match_report", "Звіт матчу"
        CLUB_NEWS = "club_news", "Новини клубу"
        TRANSFER = "transfer", "Трансфери"
        INTERVIEW = "interview", "Інтерв'ю"

    title = models.CharField("Заголовок", max_length=200)
    slug = models.SlugField("URL-слаг", max_length=220, unique=True)
    category = models.CharField("Категорія", max_length=20, choices=Category.choices)
    summary = models.TextField("Короткий опис")
    content = models.TextField("Повний текст")
    image = models.ImageField("Зображення", upload_to="news/", blank=True, null=True)
    published_at = models.DateTimeField("Дата публікації")
    is_published = models.BooleanField("Опубліковано", default=True)
    related_match = models.ForeignKey(
        Match,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="articles",
        verbose_name="Пов'язаний матч",
    )
    featured_player = models.ForeignKey(
        Player,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="articles",
        verbose_name="Пов'язаний гравець",
    )

    class Meta:
        db_table = "news_articles"
        verbose_name = "Новина"
        verbose_name_plural = "Новини"
        ordering = ["-published_at"]

    def get_absolute_url(self) -> str:
        return reverse("news_detail", kwargs={"slug": self.slug})

    def __str__(self) -> str:
        return self.title
