import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Coach',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('first_name', models.CharField(max_length=60, verbose_name="Ім'я")),
                ('last_name', models.CharField(max_length=60, verbose_name='Прізвище')),
                ('role', models.CharField(choices=[('head', 'Головний тренер'), ('assistant', 'Асистент тренера'), ('goalkeeper', 'Тренер воротарів'), ('fitness', 'Тренер із фізпідготовки')], max_length=30, verbose_name='Посада')),
                ('experience_years', models.PositiveSmallIntegerField(verbose_name='Досвід (років)')),
                ('license_level', models.CharField(max_length=40, verbose_name='Ліцензія')),
                ('bio', models.TextField(blank=True, verbose_name='Біографія')),
                ('photo', models.ImageField(blank=True, null=True, upload_to='coaches/', verbose_name='Фото')),
                ('is_active', models.BooleanField(default=True, verbose_name='Активний')),
            ],
            options={
                'verbose_name': 'Тренер',
                'verbose_name_plural': 'Тренери',
                'db_table': 'coaches',
                'ordering': ['last_name', 'first_name'],
            },
        ),
        migrations.CreateModel(
            name='Match',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('opponent', models.CharField(max_length=100, verbose_name='Суперник')),
                ('match_date', models.DateTimeField(verbose_name='Дата та час матчу')),
                ('stadium', models.CharField(max_length=150, verbose_name='Стадіон')),
                ('is_home', models.BooleanField(default=True, verbose_name='Домашній матч')),
                ('tournament_stage', models.CharField(max_length=100, verbose_name='Етап турніру')),
                ('team_score', models.PositiveSmallIntegerField(blank=True, null=True, verbose_name='Голи ФК «Південний Буг»')),
                ('opponent_score', models.PositiveSmallIntegerField(blank=True, null=True, verbose_name='Голи суперника')),
                ('status', models.CharField(choices=[('scheduled', 'Запланований'), ('finished', 'Завершений'), ('postponed', 'Перенесений')], default='scheduled', max_length=15, verbose_name='Статус')),
                ('summary', models.TextField(blank=True, verbose_name='Огляд матчу')),
            ],
            options={
                'verbose_name': 'Матч',
                'verbose_name_plural': 'Матчі',
                'db_table': 'matches',
                'ordering': ['-match_date'],
            },
        ),
        migrations.CreateModel(
            name='Player',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('first_name', models.CharField(max_length=60, verbose_name="Ім'я")),
                ('last_name', models.CharField(max_length=60, verbose_name='Прізвище')),
                ('squad_number', models.PositiveSmallIntegerField(unique=True, verbose_name='Ігровий номер')),
                ('position', models.CharField(choices=[('GK', 'Воротар'), ('DEF', 'Захисник'), ('MID', 'Півзахисник'), ('FWD', 'Нападник')], max_length=10, verbose_name='Позиція')),
                ('birth_date', models.DateField(verbose_name='Дата народження')),
                ('height_cm', models.PositiveSmallIntegerField(verbose_name='Зріст (см)')),
                ('weight_kg', models.PositiveSmallIntegerField(verbose_name='Вага (кг)')),
                ('matches_played', models.PositiveIntegerField(default=0, verbose_name='Зіграні матчі')),
                ('goals', models.PositiveIntegerField(default=0, verbose_name='Голи')),
                ('assists', models.PositiveIntegerField(default=0, verbose_name='Асисти')),
                ('yellow_cards', models.PositiveSmallIntegerField(default=0, verbose_name='Жовті картки')),
                ('red_cards', models.PositiveSmallIntegerField(default=0, verbose_name='Червоні картки')),
                ('bio', models.TextField(blank=True, verbose_name='Біографія')),
                ('photo', models.ImageField(blank=True, null=True, upload_to='players/', verbose_name='Фото')),
                ('is_captain', models.BooleanField(default=False, verbose_name='Капітан')),
                ('is_active', models.BooleanField(default=True, verbose_name='Активний')),
            ],
            options={
                'verbose_name': 'Гравець',
                'verbose_name_plural': 'Гравці',
                'db_table': 'players',
                'ordering': ['squad_number'],
            },
        ),
        migrations.CreateModel(
            name='Season',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=20, unique=True, verbose_name='Назва сезону')),
                ('start_year', models.PositiveSmallIntegerField(verbose_name='Рік початку')),
                ('end_year', models.PositiveSmallIntegerField(verbose_name='Рік завершення')),
                ('is_current', models.BooleanField(default=False, verbose_name='Поточний сезон')),
            ],
            options={
                'verbose_name': 'Сезон',
                'verbose_name_plural': 'Сезони',
                'db_table': 'seasons',
                'ordering': ['-start_year'],
            },
        ),
        migrations.CreateModel(
            name='NewsArticle',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200, verbose_name='Заголовок')),
                ('slug', models.SlugField(max_length=220, unique=True, verbose_name='URL-слаг')),
                ('category', models.CharField(choices=[('match_report', 'Звіт матчу'), ('club_news', 'Новини клубу'), ('transfer', 'Трансфери'), ('interview', "Інтерв'ю")], max_length=20, verbose_name='Категорія')),
                ('summary', models.TextField(verbose_name='Короткий опис')),
                ('content', models.TextField(verbose_name='Повний текст')),
                ('image', models.ImageField(blank=True, null=True, upload_to='news/', verbose_name='Зображення')),
                ('published_at', models.DateTimeField(verbose_name='Дата публікації')),
                ('is_published', models.BooleanField(default=True, verbose_name='Опубліковано')),
                ('related_match', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='articles', to='club.match', verbose_name="Пов'язаний матч")),
                ('featured_player', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='articles', to='club.player', verbose_name="Пов'язаний гравець")),
            ],
            options={
                'verbose_name': 'Новина',
                'verbose_name_plural': 'Новини',
                'db_table': 'news_articles',
                'ordering': ['-published_at'],
            },
        ),
        migrations.AddField(
            model_name='match',
            name='season',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='matches', to='club.season', verbose_name='Сезон'),
        ),
        migrations.CreateModel(
            name='Trophy',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=150, verbose_name='Назва трофею')),
                ('competition', models.CharField(max_length=150, verbose_name='Турнір')),
                ('year_won', models.PositiveSmallIntegerField(verbose_name='Рік здобуття')),
                ('description', models.TextField(blank=True, verbose_name='Опис')),
                ('image', models.ImageField(blank=True, null=True, upload_to='trophies/', verbose_name='Зображення')),
                ('head_coach', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='trophies', to='club.coach', verbose_name='Головний тренер')),
                ('season', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='trophies', to='club.season', verbose_name='Сезон')),
            ],
            options={
                'verbose_name': 'Трофей',
                'verbose_name_plural': 'Трофеї',
                'db_table': 'trophies',
                'ordering': ['-year_won', 'title'],
            },
        ),
    ]
