from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import (
    AthleteForm,
    AthleteSelfRegistrationForm,
    CoachForm,
    CoachTeamEntryForm,
    HeatForm,
    ResultForm,
    TeamForm,
    UserLoginForm,
    UserRegistrationForm,
    VenueForm,
    CoachTeamCreateForm,
    NewAthleteFormSet,
    AthleteProfileUpdateForm,
    CoachProfileUpdateForm,
    UserAccountUpdateForm,
)
from .models import (
    Athlete,
    Coach,
    Heat,
    Result,
    Team,
    UserProfile,
    UserRole,
    Venue,
    SwimDistance,
    SwimStyle,
)


def get_user_role(user) -> str | None:
    if not user.is_authenticated:
        return None
    profile = getattr(user, "profile", None)
    if profile:
        return profile.role
    if user.is_superuser:
        return UserRole.ORGANIZER
    return None


def role_required(*allowed_roles: str):
    """Проверяет, что авторизованный пользователь имеет одну из разрешённых ролей."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            role = get_user_role(request.user)
            if role not in allowed_roles:
                raise PermissionDenied(
                    "У вас недостаточно прав для выполнения этого действия."
                )
            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator


def home_view(request):
    """Главная страница: обзор заплывов, корпусов, команд и последних результатов."""
    heats = Heat.objects.select_related("venue").all()[:6]
    venues = Venue.objects.all()
    teams = Team.objects.select_related("coach").all()[:6]
    results = Result.objects.select_related(
        "athlete", "athlete__team", "heat", "heat__venue"
    ).all()[:8]

    context = {
        "heats": heats,
        "venues": venues,
        "teams": teams,
        "results": results,
        "user_role": get_user_role(request.user),
        "counts": {
            "venues": Venue.objects.count(),
            "heats": Heat.objects.count(),
            "teams": Team.objects.count(),
            "athletes": Athlete.objects.count(),
            "coaches": Coach.objects.count(),
            "results": Result.objects.count(),
        },
    }
    return render(request, "competitions/home.html", context)


class CustomLoginView(LoginView):
    template_name = "competitions/auth/login.html"
    authentication_form = UserLoginForm

    def form_valid(self, form):
        messages.success(self.request, f"Добро пожаловать, {form.get_user().username}!")
        return super().form_valid(form)


def logout_view(request):
    logout(request)
    messages.info(request, "Вы вышли из аккаунта.")
    return redirect("competitions:home")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("competitions:home")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно!")
            return redirect("competitions:home")
    else:
        form = UserRegistrationForm()

    return render(request, "competitions/auth/register.html", {"form": form})


@login_required
def profile_view(request):
    """Страница личного профиля пользователя с его информацией."""
    profile: UserProfile | None = getattr(request.user, "profile", None)
    athlete = profile.athlete if profile else None
    coach = profile.coach if profile else None

    athlete_results = []
    coach_teams = []

    if athlete:
        athlete_results = (
            Result.objects.filter(athlete=athlete)
            .select_related("heat", "heat__venue")
            .order_by("-heat__start_time")
        )
    if coach:
        coach_teams = coach.teams.prefetch_related("athletes").all()

    context = {
        "profile": profile,
        "role": get_user_role(request.user),
        "athlete": athlete,
        "coach": coach,
        "athlete_results": athlete_results,
        "coach_teams": coach_teams,
    }
    return render(request, "competitions/auth/profile.html", context)


# --- Профиль пользователя и редактирование ---


@login_required
def profile_edit_view(request):
    """Редактирование личной информации пользователя."""
    profile: UserProfile | None = getattr(request.user, "profile", None)
    athlete = profile.athlete if profile else None
    coach = profile.coach if profile else None

    if request.method == "POST":
        user_form = UserAccountUpdateForm(request.POST, instance=request.user)
        entity_form = None

        if athlete:
            entity_form = AthleteProfileUpdateForm(request.POST, instance=athlete)
        elif coach:
            entity_form = CoachProfileUpdateForm(request.POST, instance=coach)

        is_valid = user_form.is_valid() and (
            entity_form is None or entity_form.is_valid()
        )
        if is_valid:
            user_form.save()
            if entity_form:
                entity_form.save()
            messages.success(request, "Профиль успешно обновлён!")
            return redirect("competitions:profile")
    else:
        user_form = UserAccountUpdateForm(instance=request.user)
        entity_form = None
        if athlete:
            entity_form = AthleteProfileUpdateForm(instance=athlete)
        elif coach:
            entity_form = CoachProfileUpdateForm(instance=coach)

    return render(
        request,
        "competitions/auth/profile_edit.html",
        {
            "user_form": user_form,
            "entity_form": entity_form,
            "profile": profile,
        },
    )


# --- Публичные страницы просмотра данных (доступны любому пользователю) ---


def venue_list_view(request):
    venues = Venue.objects.all()
    return render(request, "competitions/venues/list.html", {"venues": venues})


def heat_list_view(request):
    heats = Heat.objects.select_related("venue").all()
    style_filter = request.GET.get("style", "").strip()
    distance_filter = request.GET.get("distance", "").strip()
    venue_filter = request.GET.get("venue", "").strip()

    if style_filter:
        heats = heats.filter(style__icontains=style_filter)
    if distance_filter:
        heats = heats.filter(distance=distance_filter)
    if venue_filter:
        heats = heats.filter(venue_id=venue_filter)

    context = {
        "heats": heats,
        "venues": Venue.objects.all(),
        "styles": SwimStyle.choices,
        "distances": SwimDistance.choices,
        "style_filter": style_filter,
        "distance_filter": distance_filter,
        "venue_filter": venue_filter,
    }
    return render(request, "competitions/heats/list.html", context)


def heat_detail_view(request, pk: int):
    heat = get_object_or_404(Heat.objects.select_related("venue"), pk=pk)
    entries = heat.results.select_related("athlete", "athlete__team").all()
    return render(
        request,
        "competitions/heats/detail.html",
        {"heat": heat, "entries": entries},
    )


def coach_list_view(request):
    coaches = Coach.objects.prefetch_related("teams").all()
    return render(request, "competitions/coaches/list.html", {"coaches": coaches})


def team_list_view(request):
    teams = Team.objects.select_related("coach").prefetch_related("athletes").all()
    return render(request, "competitions/teams/list.html", {"teams": teams})


def athlete_list_view(request):
    athletes = Athlete.objects.select_related("team", "team__coach").all()
    return render(request, "competitions/athletes/list.html", {"athletes": athletes})


def result_list_view(request):
    results = Result.objects.select_related(
        "athlete", "athlete__team", "heat", "heat__venue"
    ).all()
    return render(request, "competitions/results/list.html", {"results": results})


# --- Заявки: Спортсмен и Тренер ---


@role_required(UserRole.ATHLETE)
def athlete_apply_view(request, heat_id: int | None = None):
    profile: UserProfile | None = getattr(request.user, "profile", None)
    athlete = profile.athlete if profile else None

    if not athlete:
        messages.error(
            request,
            "К вашему аккаунту не привязана карточка спортсмена. Обратитесь к организатору.",
        )
        return redirect("competitions:home")

    initial = {}
    if heat_id:
        initial["heat"] = get_object_or_404(Heat, pk=heat_id)

    if request.method == "POST":
        form = AthleteSelfRegistrationForm(request.POST, athlete=athlete)
        if form.is_valid():
            Result.objects.create(
                athlete=athlete,
                heat=form.cleaned_data["heat"],
                lane_order=form.cleaned_data.get("lane_order"),
            )
            messages.success(request, "Ваша заявка на заплыв успешно отправлена!")
            return redirect("competitions:result_list")
    else:
        form = AthleteSelfRegistrationForm(initial=initial, athlete=athlete)

    my_entries = Result.objects.filter(athlete=athlete).select_related(
        "heat", "heat__venue"
    )
    return render(
        request,
        "competitions/entries/athlete_apply.html",
        {"form": form, "athlete": athlete, "my_entries": my_entries},
    )


@role_required(UserRole.ATHLETE)
@require_POST
def athlete_cancel_entry_view(request, result_id: int):
    profile: UserProfile | None = getattr(request.user, "profile", None)
    athlete = profile.athlete if profile else None

    if not athlete:
        messages.error(request, "К вашему аккаунту не привязана карточка спортсмена.")
        return redirect("competitions:home")

    entry = get_object_or_404(
        Result.objects.select_related("heat"),
        pk=result_id,
        athlete=athlete,
    )

    if entry.final_time or entry.split_time:
        messages.error(
            request,
            "Нельзя отменить заявку, по которой уже внесены результаты заплыва.",
        )
        return redirect("competitions:athlete_apply")

    heat_title = str(entry.heat)
    entry.delete()
    messages.info(request, f"Заявка на «{heat_title}» отменена.")
    return redirect("competitions:athlete_apply")


@role_required(UserRole.COACH)
def coach_apply_team_view(request, heat_id: int | None = None):
    """Тренер заявляет команду на заплыв"""
    profile: UserProfile | None = getattr(request.user, "profile", None)
    coach = profile.coach if profile else None
    team_entries = (
        Result.objects.filter(athlete__team__coach=coach)
        .select_related("athlete", "athlete__team", "heat")
        .order_by("-heat__start_time", "athlete__last_name")
    )

    if not coach:
        messages.error(
            request,
            "К вашему аккаунту не привязана карточка тренера. Обратитесь к организатору.",
        )
        return redirect("competitions:home")

    initial = {}
    if heat_id:
        initial["heat"] = get_object_or_404(Heat, pk=heat_id)

    if request.method == "POST":
        form = CoachTeamEntryForm(request.POST, coach=coach)
        if form.is_valid():
            heat = form.cleaned_data["heat"]
            selected_athletes = form.cleaned_data["athletes"]
            with transaction.atomic():
                for athlete in selected_athletes:
                    Result.objects.create(athlete=athlete, heat=heat)
            messages.success(
                request,
                f"Заявлено спортсменов: {selected_athletes.count()} на «{heat}».",
            )
            return redirect("competitions:result_list")
    else:
        form = CoachTeamEntryForm(initial=initial, coach=coach)

    coach_teams = coach.teams.prefetch_related("athletes").all()
    return render(
        request,
        "competitions/entries/coach_apply.html",
        {
            "form": form,
            "coach": coach,
            "coach_teams": coach_teams,
            "team_entries": team_entries,
        },
    )


@role_required(UserRole.COACH)
def coach_team_create_view(request):
    """Тренер создает команду"""
    profile: UserProfile | None = getattr(request.user, "profile", None)
    coach = profile.coach if profile else None

    if not coach:
        messages.error(
            request,
            "К вашему аккаунту не привязана карточка тренера. Обратитесь к организатору.",
        )
        return redirect("competitions:home")

    if request.method == "POST":
        form = CoachTeamCreateForm(request.POST, coach=coach)
        formset = NewAthleteFormSet(request.POST, prefix="athletes")
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                team = form.save(commit=False)
                team.coach = coach
                team.members_count = 0
                team.save()

                selected_athletes = form.cleaned_data.get("existing_athletes")
                if selected_athletes:
                    for athlete in selected_athletes:
                        athlete.team = team
                        athlete.save()

                for athlete_form in formset:
                    data = athlete_form.cleaned_data
                    if data and (data.get("last_name") or data.get("first_name")):
                        Athlete.objects.create(
                            team=team,
                            last_name=data["last_name"].strip(),
                            first_name=data["first_name"].strip(),
                            middle_name=data.get("middle_name", "").strip(),
                            gender=data["gender"],
                            birth_date=data["birth_date"],
                            rank=data.get("rank") or "",
                        )

                team.sync_members_count()

            messages.success(
                request, f"Команда «{team.name}» создана, состав обновлён!"
            )
            return redirect("competitions:coach_apply")
    else:
        form = CoachTeamCreateForm(coach=coach)
        formset = NewAthleteFormSet(prefix="athletes")

    return render(
        request,
        "competitions/entries/coach_team_create.html",
        {"form": form, "formset": formset, "coach": coach},
    )


@role_required(UserRole.COACH)
@require_POST
def coach_cancel_entry_view(request, result_id: int):
    """Тренер отменяет заявку"""
    profile: UserProfile | None = getattr(request.user, "profile", None)
    coach = profile.coach if profile else None

    if not coach:
        messages.error(
            request,
            "К вашему аккаунту не привязана карточка тренера. Обратитесь к организатору.",
        )
        return redirect("competitions:home")

    entry = get_object_or_404(
        Result.objects.select_related("athlete", "athlete__team", "heat"),
        pk=result_id,
        athlete__team__coach=coach,
    )

    if entry.final_time or entry.split_time:
        messages.error(
            request,
            "Нельзя отменить заявку, по которой уже внесены результаты заплыва.",
        )
        return redirect("competitions:coach_apply")

    athlete_name = str(entry.athlete)
    heat_title = str(entry.heat)
    entry.delete()
    messages.info(
        request, f"Заявка спортсмена {athlete_name} на «{heat_title}» отменена."
    )
    return redirect("competitions:coach_apply")


# --- Полный CRUD для организатора по всем сущностям ---


def _organizer_crud_list(request, queryset, template_name: str, context_key: str):
    return render(request, template_name, {context_key: queryset})


def _organizer_crud_save(
    request,
    form_class,
    template_name: str,
    redirect_url: str,
    title: str,
    instance=None,
):
    if request.method == "POST":
        form = form_class(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Изменения успешно сохранены.")
            return redirect(redirect_url)
    else:
        form = form_class(instance=instance)

    return render(
        request,
        template_name,
        {"form": form, "title": title, "is_edit": instance is not None},
    )


def _organizer_crud_delete(request, obj, template_name: str, redirect_url: str):
    if request.method == "POST":
        obj.delete()
        messages.success(request, "Запись удалена.")
        return redirect(redirect_url)
    return render(request, template_name, {"object": obj, "cancel_url": redirect_url})


# Корпуса (Venue)
@role_required(UserRole.ORGANIZER)
def organizer_venue_list(request):
    return _organizer_crud_list(
        request, Venue.objects.all(), "competitions/organizer/venues.html", "venues"
    )


@role_required(UserRole.ORGANIZER)
def organizer_venue_create(request):
    return _organizer_crud_save(
        request,
        VenueForm,
        "competitions/organizer/form.html",
        "competitions:org_venues",
        "Добавить корпус",
    )


@role_required(UserRole.ORGANIZER)
def organizer_venue_edit(request, pk: int):
    venue = get_object_or_404(Venue, pk=pk)
    return _organizer_crud_save(
        request,
        VenueForm,
        "competitions/organizer/form.html",
        "competitions:org_venues",
        "Редактировать корпус",
        instance=venue,
    )


@role_required(UserRole.ORGANIZER)
def organizer_venue_delete(request, pk: int):
    venue = get_object_or_404(Venue, pk=pk)
    return _organizer_crud_delete(
        request,
        venue,
        "competitions/organizer/confirm_delete.html",
        "competitions:org_venues",
    )


# Заплывы (Heat)
@role_required(UserRole.ORGANIZER)
def organizer_heat_list(request):
    return _organizer_crud_list(
        request,
        Heat.objects.select_related("venue").all(),
        "competitions/organizer/heats.html",
        "heats",
    )


@role_required(UserRole.ORGANIZER)
def organizer_heat_create(request):
    return _organizer_crud_save(
        request,
        HeatForm,
        "competitions/organizer/form.html",
        "competitions:org_heats",
        "Добавить заплыв",
    )


@role_required(UserRole.ORGANIZER)
def organizer_heat_edit(request, pk: int):
    heat = get_object_or_404(Heat, pk=pk)
    return _organizer_crud_save(
        request,
        HeatForm,
        "competitions/organizer/form.html",
        "competitions:org_heats",
        "Редактировать заплыв",
        instance=heat,
    )


@role_required(UserRole.ORGANIZER)
def organizer_heat_delete(request, pk: int):
    heat = get_object_or_404(Heat, pk=pk)
    return _organizer_crud_delete(
        request,
        heat,
        "competitions/organizer/confirm_delete.html",
        "competitions:org_heats",
    )


# Тренеры (Coach)
@role_required(UserRole.ORGANIZER)
def organizer_coach_list(request):
    return _organizer_crud_list(
        request, Coach.objects.all(), "competitions/organizer/coaches.html", "coaches"
    )


@role_required(UserRole.ORGANIZER)
def organizer_coach_create(request):
    return _organizer_crud_save(
        request,
        CoachForm,
        "competitions/organizer/form.html",
        "competitions:org_coaches",
        "Добавить тренера",
    )


@role_required(UserRole.ORGANIZER)
def organizer_coach_edit(request, pk: int):
    coach = get_object_or_404(Coach, pk=pk)
    return _organizer_crud_save(
        request,
        CoachForm,
        "competitions/organizer/form.html",
        "competitions:org_coaches",
        "Редактировать тренера",
        instance=coach,
    )


@role_required(UserRole.ORGANIZER)
def organizer_coach_delete(request, pk: int):
    coach = get_object_or_404(Coach, pk=pk)
    return _organizer_crud_delete(
        request,
        coach,
        "competitions/organizer/confirm_delete.html",
        "competitions:org_coaches",
    )


# Команды (Team)
@role_required(UserRole.ORGANIZER)
def organizer_team_list(request):
    return _organizer_crud_list(
        request,
        Team.objects.select_related("coach").all(),
        "competitions/organizer/teams.html",
        "teams",
    )


@role_required(UserRole.ORGANIZER)
def organizer_team_create(request):
    return _organizer_crud_save(
        request,
        TeamForm,
        "competitions/organizer/form.html",
        "competitions:org_teams",
        "Добавить команду",
    )


@role_required(UserRole.ORGANIZER)
def organizer_team_edit(request, pk: int):
    team = get_object_or_404(Team, pk=pk)
    return _organizer_crud_save(
        request,
        TeamForm,
        "competitions/organizer/form.html",
        "competitions:org_teams",
        "Редактировать команду",
        instance=team,
    )


@role_required(UserRole.ORGANIZER)
def organizer_team_delete(request, pk: int):
    team = get_object_or_404(Team, pk=pk)
    return _organizer_crud_delete(
        request,
        team,
        "competitions/organizer/confirm_delete.html",
        "competitions:org_teams",
    )


# Спортсмены (Athlete)
@role_required(UserRole.ORGANIZER)
def organizer_athlete_list(request):
    return _organizer_crud_list(
        request,
        Athlete.objects.select_related("team").all(),
        "competitions/organizer/athletes.html",
        "athletes",
    )


@role_required(UserRole.ORGANIZER)
def organizer_athlete_create(request):
    return _organizer_crud_save(
        request,
        AthleteForm,
        "competitions/organizer/form.html",
        "competitions:org_athletes",
        "Добавить спортсмена",
    )


@role_required(UserRole.ORGANIZER)
def organizer_athlete_edit(request, pk: int):
    athlete = get_object_or_404(Athlete, pk=pk)
    return _organizer_crud_save(
        request,
        AthleteForm,
        "competitions/organizer/form.html",
        "competitions:org_athletes",
        "Редактировать спортсмена",
        instance=athlete,
    )


@role_required(UserRole.ORGANIZER)
def organizer_athlete_delete(request, pk: int):
    athlete = get_object_or_404(Athlete, pk=pk)
    return _organizer_crud_delete(
        request,
        athlete,
        "competitions/organizer/confirm_delete.html",
        "competitions:org_athletes",
    )


# Результаты / заявки (Result)
@role_required(UserRole.ORGANIZER)
def organizer_result_list(request):
    return _organizer_crud_list(
        request,
        Result.objects.select_related("athlete", "heat").all(),
        "competitions/organizer/results.html",
        "results",
    )


@role_required(UserRole.ORGANIZER)
def organizer_result_create(request):
    return _organizer_crud_save(
        request,
        ResultForm,
        "competitions/organizer/form.html",
        "competitions:org_results",
        "Добавить результат / заявку",
    )


@role_required(UserRole.ORGANIZER)
def organizer_result_edit(request, pk: int):
    result = get_object_or_404(Result, pk=pk)
    return _organizer_crud_save(
        request,
        ResultForm,
        "competitions/organizer/form.html",
        "competitions:org_results",
        "Редактировать результат / заявку",
        instance=result,
    )


@role_required(UserRole.ORGANIZER)
def organizer_result_delete(request, pk: int):
    result = get_object_or_404(Result, pk=pk)
    return _organizer_crud_delete(
        request,
        result,
        "competitions/organizer/confirm_delete.html",
        "competitions:org_results",
    )
