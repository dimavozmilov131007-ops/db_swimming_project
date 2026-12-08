from django import forms
from django.db import models
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import (
    Athlete,
    Coach,
    Gender,
    Heat,
    Result,
    Team,
    UserProfile,
    UserRole,
    Venue,
    SportsRank,
)


class StyledFormMixin:
    """Добавляет единые CSS-классы ко всем полям форм."""

    def _init_styles(self) -> None:
        for field_name, field in self.fields.items():
            widget = field.widget
            existing_class = widget.attrs.get("class", "")
            if isinstance(widget, forms.CheckboxSelectMultiple):
                widget.attrs["class"] = f"{existing_class} checkbox-list".strip()
            elif isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = f"{existing_class} form-checkbox".strip()
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = f"{existing_class} form-select".strip()
            else:
                widget.attrs["class"] = f"{existing_class} form-input".strip()


class UserLoginForm(StyledFormMixin, AuthenticationForm):
    """Форма входа на сайт."""

    username = forms.CharField(label="Логин")
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_styles()


class UserRegistrationForm(StyledFormMixin, UserCreationForm):
    """Регистрация пользователя с выбором роли и привязкой профиля."""

    # email = forms.EmailField(label="Email", required=False)
    role = forms.ChoiceField(
        label="Роль на сайте",
        choices=UserRole.choices[:2],
        initial=UserRole.ATHLETE,
    )

    # Опциональная привязка к уже созданной карточке или создание новой
    existing_athlete = forms.ModelChoiceField(
        label="Существующий профиль спортсмена (если уже в базе)",
        queryset=Athlete.objects.filter(user_profile__isnull=True),
        required=False,
    )
    existing_coach = forms.ModelChoiceField(
        label="Существующий профиль тренера (если уже в базе)",
        queryset=Coach.objects.filter(user_profile__isnull=True),
        required=False,
    )

    # Поля для автосоздания карточки спортсмена или тренера
    last_name = forms.CharField(label="Фамилия", max_length=100, required=False)
    first_name = forms.CharField(label="Имя", max_length=100, required=False)
    middle_name = forms.CharField(label="Отчество", max_length=100, required=False)
    gender = forms.ChoiceField(
        label="Пол",
        choices=[("", "---")] + list(Gender.choices),
        required=False,
    )
    birth_date = forms.DateField(
        label="Дата рождения",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    rank = forms.ChoiceField(
        label="Разряд (для спортсмена)",
        choices=[("", "---")] + list(SportsRank.choices),
        required=False,
    )
    team = forms.ModelChoiceField(
        label="Команда (для спортсмена)",
        queryset=Team.objects.select_related("coach").all(),
        required=False,
    )
    experience = forms.FloatField(
        label="Стаж, лет (для тренера)",
        min_value=0.0,
        required=False,
    )

    class Meta(UserCreationForm.Meta):
        model = User
        # fields = ("username", "email")
        fields = ("username",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Логин"
        self.fields["password1"].label = "Пароль"
        self.fields["password2"].label = "Подтверждение пароля"
        self._init_styles()

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        existing_athlete = cleaned_data.get("existing_athlete")
        existing_coach = cleaned_data.get("existing_coach")

        if role == UserRole.ATHLETE and not existing_athlete:
            for req_field, label in [
                ("last_name", "Фамилия"),
                ("first_name", "Имя"),
                ("gender", "Пол"),
                ("birth_date", "Дата рождения"),
            ]:
                if not cleaned_data.get(req_field):
                    self.add_error(
                        req_field,
                        f"Поле «{label}» обязательно для создания профиля спортсмена.",
                    )

        if role == UserRole.COACH and not existing_coach:
            for req_field, label in [
                ("last_name", "Фамилия"),
                ("first_name", "Имя"),
                ("gender", "Пол"),
                ("birth_date", "Дата рождения"),
                ("experience", "Стаж"),
            ]:
                if cleaned_data.get(req_field) in (None, ""):
                    self.add_error(
                        req_field,
                        f"Поле «{label}» обязательно для создания профиля тренера.",
                    )

        return cleaned_data

    def save(self, commit: bool = True) -> User:
        user = super().save(commit=False)
        # user.email = self.cleaned_data.get("email", "")
        if commit:
            user.save()

        role = self.cleaned_data["role"]
        athlete_obj = None
        coach_obj = None

        if role == UserRole.ATHLETE:
            athlete_obj = self.cleaned_data.get("existing_athlete")
            if not athlete_obj:
                athlete_obj = Athlete.objects.create(
                    team=self.cleaned_data.get("team"),
                    last_name=self.cleaned_data["last_name"].strip(),
                    first_name=self.cleaned_data["first_name"].strip(),
                    middle_name=self.cleaned_data.get("middle_name", "").strip(),
                    gender=self.cleaned_data["gender"],
                    birth_date=self.cleaned_data["birth_date"],
                    rank=self.cleaned_data.get("rank", "").strip(),
                )
        elif role == UserRole.COACH:
            coach_obj = self.cleaned_data.get("existing_coach")
            if not coach_obj:
                coach_obj = Coach.objects.create(
                    last_name=self.cleaned_data["last_name"].strip(),
                    first_name=self.cleaned_data["first_name"].strip(),
                    middle_name=self.cleaned_data.get("middle_name", "").strip(),
                    gender=self.cleaned_data["gender"],
                    birth_date=self.cleaned_data["birth_date"],
                    experience=self.cleaned_data["experience"],
                )

        if commit:
            UserProfile.objects.create(
                user=user,
                role=role,
                athlete=athlete_obj,
                coach=coach_obj,
            )
        return user


class UserAccountUpdateForm(StyledFormMixin, forms.ModelForm):
    """Редактирование базовых данных аккаунта пользователя."""

    email = forms.EmailField(label="Email", required=False)

    class Meta:
        model = User
        fields = ["email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_styles()


class AthleteProfileUpdateForm(StyledFormMixin, forms.ModelForm):
    """Редактирование данных карточки спортсмена."""

    class Meta:
        model = Athlete
        fields = [
            "last_name",
            "first_name",
            "middle_name",
            "gender",
            "birth_date",
            "rank",
            "team",
        ]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.birth_date:
            self.initial["birth_date"] = self.instance.birth_date.strftime("%Y-%m-%d")
        self._init_styles()


class CoachProfileUpdateForm(StyledFormMixin, forms.ModelForm):
    """Редактирование данных карточки тренера."""

    class Meta:
        model = Coach
        fields = [
            "last_name",
            "first_name",
            "middle_name",
            "gender",
            "birth_date",
            "experience",
        ]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.birth_date:
            self.initial["birth_date"] = self.instance.birth_date.strftime("%Y-%m-%d")
        self._init_styles()


class AthleteSelfRegistrationForm(StyledFormMixin, forms.Form):
    """Заявка спортсмена на выбранный заплыв."""

    heat = forms.ModelChoiceField(
        label="Заплыв",
        queryset=Heat.objects.select_related("venue").all(),
    )
    # lane_order = forms.IntegerField(
    #     label="Желаемый порядковый номер / дорожка",
    #     min_value=1,
    #     required=False,
    # )

    def __init__(self, *args, athlete: Athlete | None = None, **kwargs):
        self.athlete = athlete
        super().__init__(*args, **kwargs)
        self._init_styles()

    def clean(self):
        cleaned_data = super().clean()
        heat = cleaned_data.get("heat")
        lane_order = cleaned_data.get("lane_order")

        if self.athlete and heat:
            if Result.objects.filter(athlete=self.athlete, heat=heat).exists():
                raise ValidationError("Вы уже подали заявку на этот заплыв.")
            if (
                lane_order
                and Result.objects.filter(heat=heat, lane_order=lane_order).exists()
            ):
                self.add_error(
                    "lane_order",
                    "Этот порядковый номер уже занят в выбранном заплыве.",
                )
        return cleaned_data


class CoachTeamEntryForm(StyledFormMixin, forms.Form):
    """Заявка тренером группы спортсменов (команды) на заплыв."""

    heat = forms.ModelChoiceField(
        label="Заплыв",
        queryset=Heat.objects.select_related("venue").all(),
    )
    athletes = forms.ModelMultipleChoiceField(
        label="Спортсмены для заявки",
        queryset=Athlete.objects.none(),
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, coach: Coach | None = None, **kwargs):
        self.coach = coach
        super().__init__(*args, **kwargs)
        if coach:
            self.fields["athletes"].queryset = Athlete.objects.filter(
                team__coach=coach
            ).select_related("team")
        self._init_styles()

    def clean(self):
        cleaned_data = super().clean()
        heat = cleaned_data.get("heat")
        athletes = cleaned_data.get("athletes")

        if heat and athletes:
            already_entered = list(
                Result.objects.filter(heat=heat, athlete__in=athletes)
                .select_related("athlete")
                .values_list("athlete__last_name", "athlete__first_name")
            )
            if already_entered:
                names = ", ".join(f"{last} {first}" for last, first in already_entered)
                raise ValidationError(
                    f"Следующие спортсмены уже заявлены на этот заплыв: {names}."
                )
        return cleaned_data


class NewAthleteItemForm(StyledFormMixin, forms.Form):
    """Один новый спортсмен для добавления в команду."""

    last_name = forms.CharField(
        label="Фамилия",
        max_length=100,
        required=False,
    )
    first_name = forms.CharField(
        label="Имя",
        max_length=100,
        required=False,
    )
    middle_name = forms.CharField(
        label="Отчество",
        max_length=100,
        required=False,
    )
    gender = forms.ChoiceField(
        label="Пол",
        choices=[("", "---")] + list(Gender.choices),
        required=False,
    )
    birth_date = forms.DateField(
        label="Дата рождения",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    rank = forms.ChoiceField(
        label="Разряд",
        choices=[("", "---")] + list(SportsRank.choices),
        required=False,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_styles()

    def has_any_input(self) -> bool:
        data = self.cleaned_data if hasattr(self, "cleaned_data") else {}
        return any(
            bool(data.get(f))
            for f in (
                "last_name",
                "first_name",
                "middle_name",
                "gender",
                "birth_date",
                "rank",
            )
        )

    def clean(self):
        cleaned_data = super().clean()
        has_any = any(
            bool(cleaned_data.get(f))
            for f in (
                "last_name",
                "first_name",
                "middle_name",
                "gender",
                "birth_date",
                "rank",
            )
        )
        if has_any:
            for field_name, label in [
                ("last_name", "Фамилия"),
                ("first_name", "Имя"),
                ("gender", "Пол"),
                ("birth_date", "Дата рождения"),
            ]:
                if not cleaned_data.get(field_name):
                    self.add_error(
                        field_name,
                        f"Укажите «{label}», если добавляете этого спортсмена.",
                    )
        return cleaned_data


NewAthleteFormSet = forms.formset_factory(
    NewAthleteItemForm,
    extra=1,
    can_delete=False,
)


class CoachTeamCreateForm(StyledFormMixin, forms.ModelForm):
    """Создание команды тренером с выбором существующих спортсменов."""

    existing_athletes = forms.ModelMultipleChoiceField(
        label="Добавить существующих спортсменов в команду",
        queryset=Athlete.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = Team
        fields = ["name", "region"]

    def __init__(self, *args, coach: Coach | None = None, **kwargs):
        self.coach = coach
        super().__init__(*args, **kwargs)
        if coach:
            self.fields["existing_athletes"].queryset = Athlete.objects.filter(
                models.Q(team__isnull=True) | models.Q(team__coach=coach)
            ).select_related("team")
        else:
            self.fields["existing_athletes"].queryset = Athlete.objects.filter(
                team__isnull=True
            )
        self._init_styles()


# --- Формы полного CRUD для организатора ---


class CoachForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Coach
        fields = [
            "last_name",
            "first_name",
            "middle_name",
            "gender",
            "birth_date",
            "experience",
        ]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_styles()


class TeamForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Team
        fields = ["coach", "name", "region", "members_count"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_styles()


class AthleteForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Athlete
        fields = [
            "team",
            "last_name",
            "first_name",
            "middle_name",
            "gender",
            "birth_date",
            "rank",
        ]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_styles()


class VenueForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Venue
        fields = ["address", "pool_length", "building_number", "working_hours"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_styles()


class HeatForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Heat
        fields = ["venue", "start_time", "distance", "style"]
        widgets = {
            "start_time": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.start_time:
            self.initial["start_time"] = self.instance.start_time.strftime(
                "%Y-%m-%dT%H:%M"
            )
        self._init_styles()


class ResultForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Result
        fields = ["athlete", "heat", "lane_order", "final_time", "split_time"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_styles()
