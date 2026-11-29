from datetime import date, datetime, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from club.models import Coach, Match, NewsArticle, Player, Season, Trophy


HOME_STADIUM = "Центральний міський стадіон, верхнє поле (Миколаїв)"


class Command(BaseCommand):
    help = "Наповнює базу даних реалістичними даними ФК «Південний Буг» (Миколаїв)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Повністю очищає дані клубу перед повторним наповненням.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            NewsArticle.objects.all().delete()
            Trophy.objects.all().delete()
            Match.objects.all().delete()
            Player.objects.all().delete()
            Coach.objects.all().delete()
            Season.objects.all().delete()
            self.stdout.write(self.style.WARNING("Попередні дані клубу очищено."))

        seasons = self._seed_seasons()
        coaches = self._seed_coaches()
        players = self._seed_players()
        matches = self._seed_matches(seasons)
        trophies = self._seed_trophies(seasons, coaches["head"])
        articles = self._seed_news(matches, players)

        self.stdout.write(
            self.style.SUCCESS(
                "Базу даних успішно наповнено: "
                f"{len(seasons)} сезони, {len(coaches)} тренери, "
                f"{len(players)} гравців, {len(matches)} матчів, "
                f"{len(trophies)} трофеї, {len(articles)} новин."
            )
        )

    def _seed_seasons(self) -> dict[str, Season]:
        items = [
            ("2023/2024", 2023, 2024, False),
            ("2024/2025", 2024, 2025, False),
            ("2025/2026", 2025, 2026, True),
        ]
        result = {}
        for name, start_year, end_year, is_current in items:
            season, _ = Season.objects.update_or_create(
                name=name,
                defaults={
                    "start_year": start_year,
                    "end_year": end_year,
                    "is_current": is_current,
                },
            )
            result[name] = season
        return result

    def _seed_coaches(self) -> dict[str, Coach]:
        items = [
            {
                "key": "head",
                "first_name": "Олександр",
                "last_name": "Кравченко",
                "role": Coach.Role.HEAD,
                "experience_years": 14,
                "license_level": "UEFA A",
                "bio": (
                    "Вихованець миколаївського футболу. Очолив ФК «Південний Буг» "
                    "у 2023 році та вибудував дисципліновану гру з акцентом на "
                    "високий пресинг і швидкі переходи в атаку."
                ),
            },
            {
                "key": "assistant",
                "first_name": "Віталій",
                "last_name": "Бондаренко",
                "role": Coach.Role.ASSISTANT,
                "experience_years": 9,
                "license_level": "UEFA B",
                "bio": (
                    "Відповідає за тактичний аналіз суперників, стандартні положення "
                    "та індивідуальний розвиток півзахисників."
                ),
            },
            {
                "key": "goalkeeper",
                "first_name": "Сергій",
                "last_name": "Мельник",
                "role": Coach.Role.GOALKEEPER,
                "experience_years": 11,
                "license_level": "UEFA Goalkeeping B",
                "bio": (
                    "Колишній голкіпер першолігових команд України. Працює над грою "
                    "воротарів ногами, виходами на перехоплення та впевненістю у штрафному."
                ),
            },
            {
                "key": "fitness",
                "first_name": "Дмитро",
                "last_name": "Коваль",
                "role": Coach.Role.FITNESS,
                "experience_years": 7,
                "license_level": "UEFA Fitness B",
                "bio": (
                    "Спеціаліст із функціональної підготовки та профілактики травм. "
                    "Складає індивідуальні програми відновлення протягом сезону."
                ),
            },
        ]
        result = {}
        for item in items:
            coach, _ = Coach.objects.update_or_create(
                first_name=item["first_name"],
                last_name=item["last_name"],
                role=item["role"],
                defaults={
                    "experience_years": item["experience_years"],
                    "license_level": item["license_level"],
                    "bio": item["bio"],
                    "is_active": True,
                },
            )
            result[item["key"]] = coach
        return result

    def _seed_players(self) -> dict[int, Player]:
        items = [
            {
                "squad_number": 1,
                "first_name": "Іван",
                "last_name": "Литвиненко",
                "position": Player.Position.GK,
                "birth_date": date(1996, 4, 18),
                "height_cm": 191,
                "weight_kg": 84,
                "matches_played": 46,
                "goals": 0,
                "assists": 1,
                "yellow_cards": 2,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Основний воротар команди. Вирізняється холоднокровністю на лінії "
                    "воріт та впевненим керуванням оборонною лінією."
                ),
            },
            {
                "squad_number": 12,
                "first_name": "Ростислав",
                "last_name": "Гончар",
                "position": Player.Position.GK,
                "birth_date": date(2002, 9, 7),
                "height_cm": 188,
                "weight_kg": 80,
                "matches_played": 14,
                "goals": 0,
                "assists": 0,
                "yellow_cards": 1,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Перспективний голкіпер, вихованець миколаївської ДЮСШ. "
                    "Регулярно захищає ворота у кубкових поєдинках."
                ),
            },
            {
                "squad_number": 2,
                "first_name": "Богдан",
                "last_name": "Ткаченко",
                "position": Player.Position.DEF,
                "birth_date": date(1999, 2, 11),
                "height_cm": 180,
                "weight_kg": 75,
                "matches_played": 41,
                "goals": 2,
                "assists": 6,
                "yellow_cards": 7,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Правий захисник із високою витривалістю. Активно підключається "
                    "до флангових атак і виконує націлені навіси."
                ),
            },
            {
                "squad_number": 4,
                "first_name": "Артем",
                "last_name": "Савченко",
                "position": Player.Position.DEF,
                "birth_date": date(1994, 7, 25),
                "height_cm": 187,
                "weight_kg": 82,
                "matches_played": 62,
                "goals": 5,
                "assists": 3,
                "yellow_cards": 9,
                "red_cards": 1,
                "is_captain": True,
                "bio": (
                    "Капітан ФК «Південний Буг» і беззаперечний лідер роздягальні. "
                    "Надійний у верховій боротьбі та небезпечний під час кутових."
                ),
            },
            {
                "squad_number": 5,
                "first_name": "Максим",
                "last_name": "Коваленко",
                "position": Player.Position.DEF,
                "birth_date": date(1997, 11, 3),
                "height_cm": 185,
                "weight_kg": 79,
                "matches_played": 49,
                "goals": 3,
                "assists": 2,
                "yellow_cards": 8,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Центральний оборонець із гарним першим пасом. Формує основну "
                    "пару центрбеків разом із капітаном."
                ),
            },
            {
                "squad_number": 14,
                "first_name": "Олег",
                "last_name": "Поліщук",
                "position": Player.Position.DEF,
                "birth_date": date(2000, 6, 15),
                "height_cm": 178,
                "weight_kg": 73,
                "matches_played": 35,
                "goals": 1,
                "assists": 5,
                "yellow_cards": 4,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Лівий захисник із швидкісним ривком та чіпким відбором. "
                    "Впевнено закриває всю бровку."
                ),
            },
            {
                "squad_number": 22,
                "first_name": "Денис",
                "last_name": "Мороз",
                "position": Player.Position.DEF,
                "birth_date": date(2003, 1, 29),
                "height_cm": 184,
                "weight_kg": 77,
                "matches_played": 19,
                "goals": 1,
                "assists": 1,
                "yellow_cards": 3,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Універсальний захисник, здатний зіграти як у центрі, так і на "
                    "правому фланзі оборони."
                ),
            },
            {
                "squad_number": 6,
                "first_name": "Владислав",
                "last_name": "Романюк",
                "position": Player.Position.MID,
                "birth_date": date(1998, 5, 10),
                "height_cm": 182,
                "weight_kg": 76,
                "matches_played": 53,
                "goals": 4,
                "assists": 7,
                "yellow_cards": 10,
                "red_cards": 1,
                "is_captain": False,
                "bio": (
                    "Опорний півзахисник, який контролює темп гри у центрі поля "
                    "та руйнує контратаки суперників."
                ),
            },
            {
                "squad_number": 8,
                "first_name": "Євген",
                "last_name": "Демченко",
                "position": Player.Position.MID,
                "birth_date": date(1997, 8, 22),
                "height_cm": 179,
                "weight_kg": 74,
                "matches_played": 48,
                "goals": 7,
                "assists": 11,
                "yellow_cards": 6,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Центральний півзахисник із поставленим дальнім ударом та "
                    "високою культурою передач."
                ),
            },
            {
                "squad_number": 10,
                "first_name": "Андрій",
                "last_name": "Лисенко",
                "position": Player.Position.MID,
                "birth_date": date(1996, 12, 4),
                "height_cm": 176,
                "weight_kg": 71,
                "matches_played": 56,
                "goals": 12,
                "assists": 16,
                "yellow_cards": 5,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Головний плеймейкер та штатний виконавець стандартів. "
                    "Найкращий асистент команди за останні два сезони."
                ),
            },
            {
                "squad_number": 17,
                "first_name": "Назар",
                "last_name": "Павленко",
                "position": Player.Position.MID,
                "birth_date": date(2001, 3, 19),
                "height_cm": 177,
                "weight_kg": 70,
                "matches_played": 37,
                "goals": 6,
                "assists": 8,
                "yellow_cards": 3,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Технічний фланговий півзахисник, який легко обігрує опонентів "
                    "один в один і загострює гру біля штрафного."
                ),
            },
            {
                "squad_number": 21,
                "first_name": "Ілля",
                "last_name": "Захарченко",
                "position": Player.Position.MID,
                "birth_date": date(2004, 10, 12),
                "height_cm": 181,
                "weight_kg": 73,
                "matches_played": 22,
                "goals": 3,
                "assists": 4,
                "yellow_cards": 2,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Молодий центральний хавбек із відмінним баченням поля. "
                    "Дебютував за першу команду у сезоні 2024/2025."
                ),
            },
            {
                "squad_number": 7,
                "first_name": "Ярослав",
                "last_name": "Гриценко",
                "position": Player.Position.FWD,
                "birth_date": date(1999, 9, 14),
                "height_cm": 178,
                "weight_kg": 74,
                "matches_played": 39,
                "goals": 15,
                "assists": 9,
                "yellow_cards": 4,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Швидкісний фланговий нападник, здатний зміщуватися у центр "
                    "під удар із робочої правої ноги."
                ),
            },
            {
                "squad_number": 9,
                "first_name": "Кирило",
                "last_name": "Марченко",
                "position": Player.Position.FWD,
                "birth_date": date(1998, 1, 27),
                "height_cm": 186,
                "weight_kg": 81,
                "matches_played": 54,
                "goals": 24,
                "assists": 6,
                "yellow_cards": 5,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Найкращий бомбардир ФК «Південний Буг». Потужний центральний "
                    "форвард із тонким гольовим чуттям у штрафному майданчику."
                ),
            },
            {
                "squad_number": 11,
                "first_name": "Станіслав",
                "last_name": "Руденко",
                "position": Player.Position.FWD,
                "birth_date": date(2000, 7, 8),
                "height_cm": 180,
                "weight_kg": 75,
                "matches_played": 42,
                "goals": 14,
                "assists": 7,
                "yellow_cards": 3,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Мобільний нападник другого темпу. Відзначається високим "
                    "пресингом та вмінням вчасно відкритися за спини захисників."
                ),
            },
            {
                "squad_number": 19,
                "first_name": "Данило",
                "last_name": "Олійник",
                "position": Player.Position.FWD,
                "birth_date": date(2003, 11, 21),
                "height_cm": 183,
                "weight_kg": 76,
                "matches_played": 18,
                "goals": 5,
                "assists": 2,
                "yellow_cards": 1,
                "red_cards": 0,
                "is_captain": False,
                "bio": (
                    "Талановитий нападник, який часто посилює гру з лави запасних "
                    "та додає агресії у завершальній третині поля."
                ),
            },
        ]
        result = {}
        for item in items:
            squad_number = item.pop("squad_number")
            player, _ = Player.objects.update_or_create(
                squad_number=squad_number,
                defaults={**item, "is_active": True},
            )
            result[squad_number] = player
        return result

    def _seed_matches(self, seasons: dict[str, Season]) -> dict[str, Match]:
        tz = timezone.get_current_timezone()
        now_local = timezone.localtime(timezone.now())

        def future_kickoff(days_ahead: int, hour: int, minute: int = 0) -> datetime:
            target = (now_local + timedelta(days=days_ahead)).replace(
                hour=hour,
                minute=minute,
                second=0,
                microsecond=0,
            )
            return target

        def past_kickoff(days_ago: int, hour: int, minute: int = 0) -> datetime:
            target = (now_local - timedelta(days=days_ago)).replace(
                hour=hour,
                minute=minute,
                second=0,
                microsecond=0,
            )
            return target

        items = [
            {
                "key": "cup_final_2024",
                "season": seasons["2023/2024"],
                "opponent": "ФК «Первомайськ»",
                "match_date": timezone.make_aware(datetime(2024, 5, 18, 16, 0), tz),
                "stadium": HOME_STADIUM,
                "is_home": True,
                "tournament_stage": "Фінал Кубка області",
                "team_score": 2,
                "opponent_score": 1,
                "status": Match.Status.FINISHED,
                "summary": (
                    "Історичний фінал у Миколаєві подарував уболівальникам справжню "
                    "драму. Кирило Марченко відкрив рахунок у першому таймі, гості "
                    "зрівняли після перерви, але на 84-й хвилині капітан Артем Савченко "
                    "замкнув подачу Андрія Лисенка з кутового й приніс клубу перший "
                    "обласний кубок."
                ),
            },
            {
                "key": "league_2024_olvia",
                "season": seasons["2023/2024"],
                "opponent": "ФК «Ольвія» (Очаків)",
                "match_date": timezone.make_aware(datetime(2024, 6, 8, 17, 0), tz),
                "stadium": "Стадіон «Артанія» (Очаків)",
                "is_home": False,
                "tournament_stage": "18-й тур Чемпіонату області",
                "team_score": 1,
                "opponent_score": 1,
                "status": Match.Status.FINISHED,
                "summary": (
                    "Напружений виїзний поєдинок завершального туру, в якому "
                    "миколаївці здобули стратегічно важливе очко завдяки влучному "
                    "удару Євгена Демченка з-за меж штрафного та забезпечили собі "
                    "бронзові медалі першості."
                ),
            },
            {
                "key": "cup_final_2025",
                "season": seasons["2024/2025"],
                "opponent": "СК «Таврія-Нова»",
                "match_date": timezone.make_aware(datetime(2025, 5, 24, 16, 30), tz),
                "stadium": HOME_STADIUM,
                "is_home": True,
                "tournament_stage": "Фінал Кубка області",
                "team_score": 3,
                "opponent_score": 0,
                "status": Match.Status.FINISHED,
                "summary": (
                    "Переконливий захист титулу на рідному верхньому полі. Дубль "
                    "Кирила Марченка та сольний прохід Ярослава Гриценка зняли "
                    "всі питання щодо переможця ще до 70-ї хвилини, а Іван Литвиненко "
                    "оформив сухий фінал."
                ),
            },
            {
                "key": "league_2025_voznesensk",
                "season": seasons["2024/2025"],
                "opponent": "ФК «Вознесенськ»",
                "match_date": timezone.make_aware(datetime(2025, 6, 14, 17, 0), tz),
                "stadium": "Центральний стадіон (Вознесенськ)",
                "is_home": False,
                "tournament_stage": "16-й тур Аматорської ліги",
                "team_score": 2,
                "opponent_score": 0,
                "status": Match.Status.FINISHED,
                "summary": (
                    "Зрілий виїзний матч із повним контролем центру поля. Голи "
                    "Станіслава Руденка та Андрія Лисенка дозволили команді "
                    "впевнено завершити сезон на високій ноті."
                ),
            },
            {
                "key": "league_r9_ingulets",
                "season": seasons["2025/2026"],
                "opponent": "ФК «Інгулець-Аматор»",
                "match_date": past_kickoff(28, 15, 0),
                "stadium": HOME_STADIUM,
                "is_home": True,
                "tournament_stage": "9-й тур Аматорської ліги",
                "team_score": 2,
                "opponent_score": 1,
                "status": Match.Status.FINISHED,
                "summary": (
                    "Пропустивши швидкий гол на початку зустрічі, «Південний Буг» "
                    "не знітився й повністю перехопив ініціативу. У другому таймі "
                    "відзначилися Станіслав Руденко та Ярослав Гриценко, оформивши "
                    "яскраву вольову перемогу перед миколаївськими трибунами."
                ),
            },
            {
                "key": "league_r10_kherson",
                "season": seasons["2025/2026"],
                "opponent": "ФК «Херсон-Сіті»",
                "match_date": past_kickoff(21, 14, 30),
                "stadium": "Стадіон «Кристал-Арена»",
                "is_home": False,
                "tournament_stage": "10-й тур Аматорської ліги",
                "team_score": 1,
                "opponent_score": 2,
                "status": Match.Status.FINISHED,
                "summary": (
                    "Принципове південне дербі на важкому осінньому газоні. "
                    "Миколаївці створили чимало нагод і забили зусиллями Назара "
                    "Павленка, проте господарів врятувала реалізація стандартів "
                    "наприкінці другого тайму."
                ),
            },
            {
                "key": "cup_qf_yuzhnoukrainsk",
                "season": seasons["2025/2026"],
                "opponent": "ФК «Южноукраїнськ»",
                "match_date": past_kickoff(14, 15, 0),
                "stadium": HOME_STADIUM,
                "is_home": True,
                "tournament_stage": "1/4 фіналу Кубка області",
                "team_score": 3,
                "opponent_score": 1,
                "status": Match.Status.FINISHED,
                "summary": (
                    "Впевнений вихід до півфіналу Кубка області. Кирило Марченко "
                    "записав до свого активу два забиті м'ячі, ще один гол додав "
                    "Данило Олійник після швидкої контратаки на 88-й хвилині."
                ),
            },
            {
                "key": "league_r11_bereznehuvate",
                "season": seasons["2025/2026"],
                "opponent": "ФК «Березнегувате»",
                "match_date": past_kickoff(7, 14, 0),
                "stadium": HOME_STADIUM,
                "is_home": True,
                "tournament_stage": "11-й тур Аматорської ліги",
                "team_score": 2,
                "opponent_score": 2,
                "status": Match.Status.FINISHED,
                "summary": (
                    "Результативна нічия з відкритим атакувальним футболом від "
                    "обох суперників. Андрій Лисенко реалізував штрафний удар у "
                    "верхній кут, а Максим Коваленко зрівняв рахунок після розіграшу "
                    "стандарту на 79-й хвилині."
                ),
            },
            {
                "key": "league_r12_olvia",
                "season": seasons["2025/2026"],
                "opponent": "ФК «Ольвія» (Очаків)",
                "match_date": future_kickoff(5, 15, 0),
                "stadium": HOME_STADIUM,
                "is_home": True,
                "tournament_stage": "12-й тур Аматорської ліги",
                "team_score": None,
                "opponent_score": None,
                "status": Match.Status.SCHEDULED,
                "summary": (
                    "Домашній поєдинок проти принципового суперника з Очакова. "
                    "Команда підходить до гри в оптимальному складі та розраховує "
                    "на підтримку миколаївських уболівальників."
                ),
            },
            {
                "key": "cup_sf_pervomaisk",
                "season": seasons["2025/2026"],
                "opponent": "ФК «Первомайськ»",
                "match_date": future_kickoff(12, 14, 0),
                "stadium": "Центральний стадіон ім. Л. Кривицького (Первомайськ)",
                "is_home": False,
                "tournament_stage": "1/2 фіналу Кубка області",
                "team_score": None,
                "opponent_score": None,
                "status": Match.Status.SCHEDULED,
                "summary": (
                    "Виїзний півфінал Кубка Миколаївської області проти фіналіста "
                    "2024 року. Переможець пари отримає путівку до вирішального "
                    "поєдинку турніру."
                ),
            },
            {
                "key": "league_r13_tavria",
                "season": seasons["2025/2026"],
                "opponent": "СК «Таврія-Нова»",
                "match_date": future_kickoff(19, 15, 0),
                "stadium": HOME_STADIUM,
                "is_home": True,
                "tournament_stage": "13-й тур Аматорської ліги",
                "team_score": None,
                "opponent_score": None,
                "status": Match.Status.SCHEDULED,
                "summary": (
                    "Повернення на рідну арену в межах 13-го туру Аматорської ліги. "
                    "Зустріч із міцним колективом, який претендує на першу трійку."
                ),
            },
            {
                "key": "league_r14_voznesensk",
                "season": seasons["2025/2026"],
                "opponent": "ФК «Вознесенськ»",
                "match_date": future_kickoff(26, 14, 30),
                "stadium": "Центральний стадіон (Вознесенськ)",
                "is_home": False,
                "tournament_stage": "14-й тур Аматорської ліги",
                "team_score": None,
                "opponent_score": None,
                "status": Match.Status.SCHEDULED,
                "summary": (
                    "Виїзне протистояння 14-го туру проти вознесенської команди, "
                    "де важливу роль відіграє дисципліна в обороні та швидкі "
                    "переходи у контратаку."
                ),
            },
        ]

        result = {}
        for item in items:
            key = item.pop("key")
            match, _ = Match.objects.update_or_create(
                season=item["season"],
                opponent=item["opponent"],
                tournament_stage=item["tournament_stage"],
                defaults={
                    "match_date": item["match_date"],
                    "stadium": item["stadium"],
                    "is_home": item["is_home"],
                    "team_score": item["team_score"],
                    "opponent_score": item["opponent_score"],
                    "status": item["status"],
                    "summary": item["summary"],
                },
            )
            result[key] = match
        return result

    def _seed_trophies(
        self,
        seasons: dict[str, Season],
        head_coach: Coach,
    ) -> list[Trophy]:
        items = [
            {
                "title": "Кубок Миколаївської області",
                "competition": "Кубок Миколаївської області",
                "year_won": 2024,
                "season": seasons["2023/2024"],
                "description": (
                    "Перший великий трофей в історії клубу, здобутий у напруженому "
                    "фіналі проти ФК «Первомайськ» із рахунком 2:1."
                ),
            },
            {
                "title": "Бронзові медалі Чемпіонату області",
                "competition": "Чемпіонат Миколаївської області",
                "year_won": 2024,
                "season": seasons["2023/2024"],
                "description": (
                    "Стабільна дистанція протягом усього сезону та найкраща різниця "
                    "м'ячів серед дебютантів першої трійки."
                ),
            },
            {
                "title": "Кубок Миколаївської області",
                "competition": "Кубок Миколаївської області",
                "year_won": 2025,
                "season": seasons["2024/2025"],
                "description": (
                    "Другий поспіль тріумф у головному кубковому турнірі регіону "
                    "після впевненої фінальної перемоги 3:0 над СК «Таврія-Нова»."
                ),
            },
            {
                "title": "Зимовий кубок Півдня",
                "competition": "Передсезонний турнір Аматорської ліги",
                "year_won": 2026,
                "season": seasons["2025/2026"],
                "description": (
                    "Перемога на традиційному зимовому турнірі без жодної поразки, "
                    "яка підтвердила готовність команди до весняної частини сезону."
                ),
            },
        ]

        trophies = []
        for item in items:
            trophy, _ = Trophy.objects.update_or_create(
                title=item["title"],
                year_won=item["year_won"],
                defaults={
                    "competition": item["competition"],
                    "season": item["season"],
                    "head_coach": head_coach,
                    "description": item["description"],
                },
            )
            trophies.append(trophy)
        return trophies

    def _seed_news(
        self,
        matches: dict[str, Match],
        players: dict[int, Player],
    ) -> list[NewsArticle]:
        now = timezone.now()
        items = [
            {
                "slug": "pivdennyi-buh-vyishov-do-pivfinalu-kubka-oblasti",
                "title": "ФК «Південний Буг» упевнено переміг «Южноукраїнськ» і вийшов до півфіналу Кубка",
                "category": NewsArticle.Category.MATCH_REPORT,
                "published_at": now - timedelta(days=13, hours=4),
                "related_match": matches["cup_qf_yuzhnoukrainsk"],
                "featured_player": players[9],
                "summary": (
                    "Дубль Кирила Марченка та точний удар Данила Олійника забезпечили "
                    "миколаївцям домашню перемогу 3:1 у чвертьфіналі Кубка області."
                ),
                "content": (
                    "На верхньому полі Центрального міського стадіону підопічні "
                    "Олександра Кравченка з перших хвилин нав'язали супернику високий "
                    "темп і швидко втілили перевагу в забиті м'ячі.\n\n"
                    "Головним героєм зустрічі став нападник Кирило Марченко, який "
                    "двічі результативно завершив флангові передачі партнерів. Гості "
                    "скоротили відставання в середині другого тайму, однак наприкінці "
                    "зустрічі Данило Олійник поставив переконливу крапку — 3:1.\n\n"
                    "У півфіналі Кубка Миколаївської області «Південний Буг» зіграє "
                    "на виїзді проти ФК «Первомайськ»."
                ),
            },
            {
                "slug": "boiovyi-myr-z-bereznehuvatym-u-11-mu-turi",
                "title": "Бойова нічия 2:2 з «Березнегуватим»: шедевр Лисенка зі штрафного",
                "category": NewsArticle.Category.MATCH_REPORT,
                "published_at": now - timedelta(days=6, hours=5),
                "related_match": matches["league_r11_bereznehuvate"],
                "featured_player": players[10],
                "summary": (
                    "Домашня зустріч 11-го туру Аматорської ліги подарувала чотири "
                    "забиті м'ячі, видовищний стандарт Андрія Лисенка та напругу до "
                    "останньої секунди."
                ),
                "content": (
                    "Поєдинок 11-го туру проти ФК «Березнегувате» перетворився на "
                    "справжню окрасу вікенду для миколаївських уболівальників. Обидві "
                    "команди зробили ставку на атакувальний футбол і не зачинялися у "
                    "власному штрафному.\n\n"
                    "Рахунок ефектним ударом зі штрафного відкрив Андрій Лисенко, "
                    "надіславши м'яч точнісінько у дев'ятку воріт гостей. Попри два "
                    "відповідні м'ячі суперника, «Південний Буг» проявив характер і "
                    "відновив рівновагу завдяки точному удару Максима Коваленка."
                ),
            },
            {
                "slug": "interviu-z-kapitanom-artemom-savchenkom",
                "title": "Артем Савченко: «На верхньому полі ми відчуваємо підтримку кожного миколаївця»",
                "category": NewsArticle.Category.INTERVIEW,
                "published_at": now - timedelta(days=4, hours=2),
                "related_match": matches["league_r12_olvia"],
                "featured_player": players[4],
                "summary": (
                    "Капітан команди поділився очікуваннями від найближчого матчу "
                    "проти «Ольвії», розповів про мікроклімат у роздягальні та "
                    "завдання на весняну частину сезону."
                ),
                "content": (
                    "Напередодні 12-го туру Аматорської ліги пресслужба клубу "
                    "поспілкувалася з капітаном команди Артемом Савченком про "
                    "підготовку до вирішальних матчів сезону.\n\n"
                    "«У нас зібрався згуртований колектив, де досвідчені гравці "
                    "завжди підтримують молодь. Коли виходимо на рідне поле й бачимо "
                    "заповнені трибуни, додаються сили на кожен підкат і кожен спринт. "
                    "Налаштовуємося виключно на перемогу проти «Ольвії» та хочемо "
                    "знову зіграти у фіналі Кубка області», — зазначив захисник."
                ),
            },
            {
                "slug": "yaroslav-hrytsenko-pidsylyv-ataku-klubu",
                "title": "Офіційно: нападник Ярослав Гриценко продовжив угоду з ФК «Південний Буг»",
                "category": NewsArticle.Category.TRANSFER,
                "published_at": now - timedelta(days=9, hours=6),
                "related_match": None,
                "featured_player": players[7],
                "summary": (
                    "Один із найрезультативніших гравців лінії атаки залишиться в "
                    "миколаївському клубі щонайменше до завершення сезону 2026/2027."
                ),
                "content": (
                    "Керівництво ФК «Південний Буг» та фланговий форвард Ярослав "
                    "Гриценко досягли домовленості про продовження співпраці. Гравець "
                    "приєднався до команди перед стартом минулої кампанії й швидко "
                    "став ключовою фігурою в атакувальних побудовах.\n\n"
                    "На рахунку нападника вже 15 забитих м'ячів і 9 результативних "
                    "передач у 39 матчах за клуб. Тренерський штаб відзначає його "
                    "вибухову швидкість та високий обсяг чорнової роботи без м'яча."
                ),
            },
            {
                "slug": "volova-peremoha-nad-inhultsem-amatorom",
                "title": "Характер синьо-золотих: вольова перемога над «Інгульцем-Аматором»",
                "category": NewsArticle.Category.MATCH_REPORT,
                "published_at": now - timedelta(days=27, hours=3),
                "related_match": matches["league_r9_ingulets"],
                "featured_player": players[11],
                "summary": (
                    "Поступившись у першому таймі, команда Олександра Кравченка "
                    "перевернула хід поєдинку після перерви та здобула три важливі очки."
                ),
                "content": (
                    "Матч 9-го туру розпочався для господарів непросто — гості "
                    "скористалися помилкою при виході з оборони й повели в рахунку. "
                    "Проте грамотні тактичні корективи у перерві змінили малюнок гри.\n\n"
                    "Станіслав Руденко відновив паритет після стрімкої комбінації "
                    "правим флангом, а за дванадцять хвилин до фінального свистка "
                    "Ярослав Гриценко забив переможний м'яч — 2:1."
                ),
            },
            {
                "slug": "onovlennia-hazonu-na-verkhnomu-poli",
                "title": "На верхньому полі Центрального стадіону завершено оновлення газону",
                "category": NewsArticle.Category.CLUB_NEWS,
                "published_at": now - timedelta(days=17, hours=1),
                "related_match": None,
                "featured_player": None,
                "summary": (
                    "Клуб спільно з дирекцією стадіону провів планову аерацію, "
                    "підсів трави та оновив розмітку домашньої арени перед серією "
                    "домашніх зустрічей."
                ),
                "content": (
                    "Домашня арена ФК «Південний Буг» — Центральний міський стадіон, "
                    "верхнє поле — повністю готова до вирішального відрізка сезону. "
                    "Агротехнічна служба виконала комплексний догляд за покриттям, "
                    "що дозволить командам демонструвати швидкий комбінаційний футбол.\n\n"
                    "Також оновлено сітки воріт та зону для вболівальників. Запрошуємо "
                    "миколаївців підтримати команду вже в найближчому турі!"
                ),
            },
            {
                "slug": "ivan-lytvynenko-pro-rol-vorotaria-u-suchasnomu-futboli",
                "title": "Іван Литвиненко: «Кожен сухий матч — це злагоджена робота всієї команди»",
                "category": NewsArticle.Category.INTERVIEW,
                "published_at": now - timedelta(days=11, hours=4),
                "related_match": None,
                "featured_player": players[1],
                "summary": (
                    "Основний голкіпер ФК «Південний Буг» розповів про тренування під "
                    "керівництвом Сергія Мельника та підготовку до серій пенальті в Кубку."
                ),
                "content": (
                    "Іван Литвиненко провів уже 46 офіційних матчів у синьо-золотій "
                    "формі та неодноразово рятував команду у критичних епізодах.\n\n"
                    "«Сучасний воротар має не лише реагувати на удари, а й розпочинати "
                    "атаки точним першим пасом. Ми багато працюємо над цим із Сергієм "
                    "Мельником, а напередодні кубкових матчів окремо вивчаємо манеру "
                    "виконання одинадцятиметрових у лідерів суперника», — поділився голкіпер."
                ),
            },
            {
                "slug": "vidkrytyi-nabir-do-yunatskoi-sektsii-klubu",
                "title": "ФК «Південний Буг» оголошує перегляд юних футболістів 2010–2013 років народження",
                "category": NewsArticle.Category.CLUB_NEWS,
                "published_at": now - timedelta(days=2, hours=3),
                "related_match": None,
                "featured_player": None,
                "summary": (
                    "Миколаївський клуб продовжує розвивати власну вертикаль підготовки "
                    "та запрошує талановиту молодь на відкриті тренування."
                ),
                "content": (
                    "Одним із ключових стратегічних напрямів ФК «Південний Буг» "
                    "залишається виховання власних кадрів у Миколаєві. Тренерський "
                    "штаб проводить відкритий перегляд гравців 2010–2013 років "
                    "народження на верхньому полі Центрального міського стадіону.\n\n"
                    "Найкращі випускники юнацьких груп отримують можливість тренуватися "
                    "разом з основним складом, як це вже успішно зробили Ілля Захарченко "
                    "та Данило Олійник."
                ),
            },
        ]

        articles = []
        for item in items:
            slug = item.pop("slug")
            article, _ = NewsArticle.objects.update_or_create(
                slug=slug,
                defaults={**item, "is_published": True},
            )
            articles.append(article)
        return articles
