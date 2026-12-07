from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from datetime import timedelta


class Gender(models.TextChoices):
    MALE = "M", "Мужской"
    FEMALE = "F", "Женский"


class UserRole(models.TextChoices):
    ATHLETE = "ATHLETE", "Спортсмен"
    COACH = "COACH", "Тренер"
    ORGANIZER = "ORGANIZER", "Организатор"


class SwimDistance(models.IntegerChoices):
    D_25 = 25, "25 м"
    D_50 = 50, "50 м"
    D_100 = 100, "100 м"
    D_200 = 200, "200 м"
    D_400 = 400, "400 м"
    D_800 = 800, "800 м"
    D_1500 = 1500, "1500 м"


class SwimStyle(models.TextChoices):
    FREESTYLE = "Вольный стиль", "Вольный стиль"
    BACKSTROKE = "На спине", "На спине"
    BREASTSTROKE = "Брасс", "Брасс"
    BUTTERFLY = "Баттерфляй", "Баттерфляй"
    MEDLEY = "Комплексное плавание", "Комплексное плавание"


class SportsRank(models.TextChoices):
    NONE = "Без разряда", "Без разряда"
    Y3 = "3-й юношеский", "3-й юношеский"
    Y2 = "2-й юношеский", "2-й юношеский"
    Y1 = "1-й юношеский", "1-й юношеский"
    R3 = "3-й взрослый", "3-й взрослый"
    R2 = "2-й взрослый", "2-й взрослый"
    R1 = "1-й взрослый", "1-й взрослый"
    KMS = "КМС", "КМС"
    MS = "МС", "МС"
    MSMK = "МСМК", "МСМК"
    ZMS = "ЗМС", "ЗМС"


class RussianRegion(models.TextChoices):
    ADYGEA = "Республика Адыгея", "Республика Адыгея"
    ALTAI_REP = "Республика Алтай", "Республика Алтай"
    BASHKORTOSTAN = "Республика Башкортостан", "Республика Башкортостан"
    BURYATIA = "Республика Бурятия", "Республика Бурятия"
    DAGESTAN = "Республика Дагестан", "Республика Дагестан"
    DPR = "Донецкая Народная Республика", "Донецкая Народная Республика"
    INGUSHETIA = "Республика Ингушетия", "Республика Ингушетия"
    KABARDINO_BALKARIA = (
        "Кабардино-Балкарская Республика",
        "Кабардино-Балкарская Республика",
    )
    KALMYKIA = "Республика Калмыкия", "Республика Калмыкия"
    KARACHAY_CHERKESSIA = (
        "Карачаево-Черкесская Республика",
        "Карачаево-Черкесская Республика",
    )
    KARELIA = "Республика Карелия", "Республика Карелия"
    KOMI = "Республика Коми", "Республика Коми"
    CRIMEA = "Республика Крым", "Республика Крым"
    LPR = "Луганская Народная Республика", "Луганская Народная Республика"
    MARI_EL = "Республика Марий Эл", "Республика Марий Эл"
    MORDOVIA = "Республика Мордовия", "Республика Мордовия"
    SAKHA = "Республика Саха (Якутия)", "Республика Саха (Якутия)"
    NORTH_OSSETIA = (
        "Республика Северная Осетия — Алания",
        "Республика Северная Осетия — Алания",
    )
    TATARSTAN = "Республика Татарстан", "Республика Татарстан"
    TYVA = "Республика Тыва", "Республика Тыва"
    UDMURTIA = "Удмуртская Республика", "Удмуртская Республика"
    KHAKASSIA = "Республика Хакасия", "Республика Хакасия"
    CHECHNYA = "Чеченская Республика", "Чеченская Республика"
    CHUVASHIA = "Чувашская Республика", "Чувашская Республика"

    ALTAI_KRAI = "Алтайский край", "Алтайский край"
    ZABAYKALSKY_KRAI = "Забайкальский край", "Забайкальский край"
    KAMCHATKA_KRAI = "Камчатский край", "Камчатский край"
    KRASNODAR_KRAI = "Краснодарский край", "Краснодарский край"
    KRASNOYARSK_KRAI = "Красноярский край", "Красноярский край"
    PERM_KRAI = "Пермский край", "Пермский край"
    PRIMORSKY_KRAI = "Приморский край", "Приморский край"
    STAVROPOL_KRAI = "Ставропольский край", "Ставропольский край"
    KHABAROVSK_KRAI = "Хабаровский край", "Хабаровский край"

    AMUR_OBL = "Амурская область", "Амурская область"
    ARKHANGELSK_OBL = "Архангельская область", "Архангельская область"
    ASTRAKHAN_OBL = "Астраханская область", "Астраханская область"
    BELGOROD_OBL = "Белгородская область", "Белгородская область"
    BRYANSK_OBL = "Брянская область", "Брянская область"
    VLADIMIR_OBL = "Владимирская область", "Владимирская область"
    VOLGOGRAD_OBL = "Волгоградская область", "Волгоградская область"
    VOLOGDA_OBL = "Вологодская область", "Вологодская область"
    VORONEZH_OBL = "Воронежская область", "Воронежская область"
    ZAPOROZHYE_OBL = "Запорожская область", "Запорожская область"
    IVANOVO_OBL = "Ивановская область", "Ивановская область"
    IRKUTSK_OBL = "Иркутская область", "Иркутская область"
    KALININGRAD_OBL = "Калининградская область", "Калининградская область"
    KALUGA_OBL = "Калужская область", "Калужская область"
    KEMEROVO_OBL = "Кемеровская область — Кузбасс", "Кемеровская область — Кузбасс"
    KIROV_OBL = "Кировская область", "Кировская область"
    KOSTROMA_OBL = "Костромская область", "Костромская область"
    KURGAN_OBL = "Курганская область", "Курганская область"
    KURSK_OBL = "Курская область", "Курская область"
    LENINGRAD_OBL = "Ленинградская область", "Ленинградская область"
    LIPETSK_OBL = "Липецкая область", "Липецкая область"
    MAGADAN_OBL = "Магаданская область", "Магаданская область"
    MOSCOW_OBL = "Московская область", "Московская область"
    MURMANSK_OBL = "Мурманская область", "Мурманская область"
    NIZHNY_NOVGOROD_OBL = "Нижегородская область", "Нижегородская область"
    NOVGOROD_OBL = "Новгородская область", "Новгородская область"
    NOVOSIBIRSK_OBL = "Новосибирская область", "Новосибирская область"
    OMSK_OBL = "Омская область", "Омская область"
    ORENBURG_OBL = "Оренбургская область", "Оренбургская область"
    OREL_OBL = "Орловская область", "Орловская область"
    PENZA_OBL = "Пензенская область", "Пензенская область"
    PSKOV_OBL = "Псковская область", "Псковская область"
    ROSTOV_OBL = "Ростовская область", "Ростовская область"
    RYAZAN_OBL = "Рязанская область", "Рязанская область"
    SAMARA_OBL = "Самарская область", "Самарская область"
    SARATOV_OBL = "Саратовская область", "Саратовская область"
    SAKHALIN_OBL = "Сахалинская область", "Сахалинская область"
    SVERDLOVSK_OBL = "Свердловская область", "Свердловская область"
    SMOLENSK_OBL = "Смоленская область", "Смоленская область"
    TAMBOV_OBL = "Тамбовская область", "Тамбовская область"
    TVER_OBL = "Тверская область", "Тверская область"
    TOMSK_OBL = "Томская область", "Томская область"
    TULA_OBL = "Тульская область", "Тульская область"
    TYUMEN_OBL = "Тюменская область", "Тюменская область"
    ULYANOVSK_OBL = "Ульяновская область", "Ульяновская область"
    KHERSON_OBL = "Херсонская область", "Херсонская область"
    CHELYABINSK_OBL = "Челябинская область", "Челябинская область"
    YAROSLAVL_OBL = "Ярославская область", "Ярославская область"

    MOSCOW = "г. Москва", "г. Москва"
    SAINT_PETERSBURG = "г. Санкт-Петербург", "г. Санкт-Петербург"
    SEVASTOPOL = "г. Севастополь", "г. Севастополь"

    JEWISH_AO = "Еврейская автономная область", "Еврейская автономная область"

    NENETS_AO = "Ненецкий автономный округ", "Ненецкий автономный округ"
    KHANTY_MANSI_AO = (
        "Ханты-Мансийский автономный округ — Югра",
        "Ханты-Мансийский автономный округ — Югра",
    )
    CHUKOTKA_AO = "Чукотский автономный округ", "Чукотский автономный округ"
    YAMALO_NENETS_AO = (
        "Ямало-Ненецкий автономный округ",
        "Ямало-Ненецкий автономный округ",
    )


class Coach(models.Model):
    """Тренер."""

    last_name = models.CharField("Фамилия", max_length=100)
    first_name = models.CharField("Имя", max_length=100)
    middle_name = models.CharField("Отчество", max_length=100, blank=True)
    gender = models.CharField("Пол", max_length=1, choices=Gender.choices)
    birth_date = models.DateField("Дата рождения")
    experience = models.FloatField(
        "Стаж (лет)",
        validators=[MinValueValidator(0.0)],
    )

    class Meta:
        verbose_name = "Тренер"
        verbose_name_plural = "Тренеры"
        ordering = ["last_name", "first_name", "middle_name"]

    def __str__(self) -> str:
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return " ".join(parts)


class Team(models.Model):
    """Команда."""

    coach = models.ForeignKey(
        Coach,
        on_delete=models.CASCADE,
        related_name="teams",
        verbose_name="Тренер",
    )
    name = models.CharField("Название", max_length=150)
    region = models.CharField(
        "Регион",
        max_length=150,
        choices=RussianRegion.choices,
    )
    members_count = models.PositiveIntegerField(
        "Кол-во человек",
        default=0,
        validators=[MinValueValidator(1)],
    )

    class Meta:
        verbose_name = "Команда"
        verbose_name_plural = "Команды"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.region})"

    def sync_members_count(self) -> None:
        """Обновляет количество спортсменов в команде по фактическим записям."""
        actual_count = self.athletes.count()
        if self.members_count != actual_count:
            Team.objects.filter(pk=self.pk).update(members_count=actual_count)
            self.members_count = actual_count


class Athlete(models.Model):
    """Спортсмен."""

    team = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="athletes",
        verbose_name="Команда",
    )
    last_name = models.CharField("Фамилия", max_length=100)
    first_name = models.CharField("Имя", max_length=100)
    middle_name = models.CharField("Отчество", max_length=100, blank=True)
    gender = models.CharField("Пол", max_length=1, choices=Gender.choices)
    birth_date = models.DateField("Дата рождения")
    rank = models.CharField(
        "Разряд",
        choices=SportsRank.choices,
    )

    class Meta:
        verbose_name = "Спортсмен"
        verbose_name_plural = "Спортсмены"
        ordering = ["last_name", "first_name", "middle_name"]

    def __str__(self) -> str:
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        full_name = " ".join(parts)
        return f"{full_name} ({self.rank})" if self.rank else full_name

    def save(self, *args, **kwargs) -> None:
        old_team_id = None
        if self.pk:
            old_team_id = (
                Athlete.objects.filter(pk=self.pk)
                .values_list("team_id", flat=True)
                .first()
            )
        super().save(*args, **kwargs)

        affected_team_ids = {cid for cid in (old_team_id, self.team_id) if cid}
        for team_id in affected_team_ids:
            team = Team.objects.filter(pk=team_id).first()
            if team:
                team.sync_members_count()

    def delete(self, *args, **kwargs):
        team_id = self.team_id
        result = super().delete(*args, **kwargs)
        if team_id:
            team = Team.objects.filter(pk=team_id).first()
            if team:
                team.sync_members_count()
        return result


class Venue(models.Model):
    """Корпус."""

    address = models.CharField("Адрес", max_length=255)
    pool_length = models.PositiveIntegerField(
        "Длина бассейна",
        choices=SwimDistance.choices[:3],
    )
    building_number = models.PositiveIntegerField(
        "№ Корпуса",
        validators=[MinValueValidator(1)],
    )
    working_hours = models.CharField(
        "Время работы",
        max_length=100,
        help_text="Например: 07:00 – 22:00 UTC",
    )

    class Meta:
        verbose_name = "Корпус"
        verbose_name_plural = "Корпуса"
        ordering = ["building_number", "id"]

    def __str__(self) -> str:
        return f"Корпус №{self.building_number} — {self.pool_length} м ({self.address})"


class Heat(models.Model):
    """Заплыв."""

    venue = models.ForeignKey(
        Venue,
        on_delete=models.CASCADE,
        related_name="heats",
        verbose_name="Корпус",
    )
    start_time = models.DateTimeField("Время старта (UTC)")
    distance = models.PositiveIntegerField(
        "Дистанция (м)",
        choices=SwimDistance.choices,
    )
    style = models.CharField(
        "Стиль",
        choices=SwimStyle.choices,
    )

    class Meta:
        verbose_name = "Заплыв"
        verbose_name_plural = "Заплывы"
        ordering = ["start_time", "id"]

    def __str__(self) -> str:
        formatted_time = self.start_time.strftime("%d.%m.%Y %H:%M UTC")
        return f"Заплыв #{self.pk}: {self.distance} м, {self.style} ({formatted_time})"


class Result(models.Model):
    """Результаты / заявка спортсмена на заплыв."""

    athlete = models.ForeignKey(
        Athlete,
        on_delete=models.CASCADE,
        related_name="results",
        verbose_name="Спортсмен",
    )
    heat = models.ForeignKey(
        Heat,
        on_delete=models.CASCADE,
        related_name="results",
        verbose_name="Заплыв",
    )
    lane_order = models.PositiveIntegerField(
        "Порядковый номер",
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
    )
    final_time = models.DurationField(
        "Итоговое время",
        help_text="Введите в формате: ЧЧ:ММ:СС.МИКСЕК",
        validators=[MinValueValidator(timedelta(0))],
        blank=True,
        null=True,
    )
    split_time = models.DurationField(
        "Сплит",
        help_text="Введите в формате: ЧЧ:ММ:СС.МИКСЕК",
        validators=[MinValueValidator(timedelta(0))],
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = "Результат"
        verbose_name_plural = "Результаты"
        ordering = ["heat", "lane_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["athlete", "heat"],
                name="unique_athlete_per_heat",
            ),
            models.UniqueConstraint(
                fields=["heat", "lane_order"],
                condition=Q(lane_order__isnull=False),
                name="unique_lane_order_per_heat",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.athlete} — {self.heat}"


class UserProfile(models.Model):
    """Профиль пользователя с ролью в системе."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="Пользователь",
    )
    role = models.CharField(
        "Роль",
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.ATHLETE,
    )
    athlete = models.OneToOneField(
        Athlete,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="user_profile",
        verbose_name="Профиль спортсмена",
    )
    coach = models.OneToOneField(
        Coach,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="user_profile",
        verbose_name="Профиль тренера",
    )

    class Meta:
        verbose_name = "Профиль пользователя"
        verbose_name_plural = "Профили пользователей"

    def __str__(self) -> str:
        return f"{self.user.username} ({self.get_role_display()})"

    def clean(self) -> None:
        super().clean()
        if self.role == UserRole.ATHLETE and self.coach_id:
            raise ValidationError("Спортсмен не может быть привязан к профилю тренера.")
        if self.role == UserRole.COACH and self.athlete_id:
            raise ValidationError("Тренер не может быть привязан к профилю спортсмена.")

    @property
    def is_athlete(self) -> bool:
        return self.role == UserRole.ATHLETE

    @property
    def is_coach(self) -> bool:
        return self.role == UserRole.COACH

    @property
    def is_organizer(self) -> bool:
        return self.role == UserRole.ORGANIZER
