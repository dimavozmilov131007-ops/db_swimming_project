from django.urls import path

from . import views

app_name = "competitions"

urlpatterns = [
    path("", views.home_view, name="home"),
    # Авторизация и регистрация
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register_view, name="register"),
    # Публичный просмотр данных
    path("venues/", views.venue_list_view, name="venue_list"),
    path("heats/", views.heat_list_view, name="heat_list"),
    path("heats/<int:pk>/", views.heat_detail_view, name="heat_detail"),
    path("coaches/", views.coach_list_view, name="coach_list"),
    path("teams/", views.team_list_view, name="team_list"),
    path("athletes/", views.athlete_list_view, name="athlete_list"),
    path("results/", views.result_list_view, name="result_list"),
    # Профиль пользователя
    path("profile/", views.profile_view, name="profile"),
    path("profile/edit/", views.profile_edit_view, name="profile_edit"),
    # Заявки и отмены спортсмена и тренера
    path("apply/athlete/", views.athlete_apply_view, name="athlete_apply"),
    path(
        "apply/athlete/<int:heat_id>/",
        views.athlete_apply_view,
        name="athlete_apply_heat",
    ),
    path("apply/coach/", views.coach_apply_team_view, name="coach_apply"),
    path(
        "apply/coach/<int:heat_id>/",
        views.coach_apply_team_view,
        name="coach_apply_heat",
    ),
    path(
        "apply/coach/team/add/", views.coach_team_create_view, name="coach_team_create"
    ),
    path(
        "apply/athlete/cancel/<int:result_id>/",
        views.athlete_cancel_entry_view,
        name="athlete_cancel_entry",
    ),
    path(
        "apply/coach/cancel/<int:result_id>/",
        views.coach_cancel_entry_view,
        name="coach_cancel_entry",
    ),
    # CRUD организатора: Корпуса
    path("manage/venues/", views.organizer_venue_list, name="org_venues"),
    path("manage/venues/add/", views.organizer_venue_create, name="org_venue_add"),
    path(
        "manage/venues/<int:pk>/edit/",
        views.organizer_venue_edit,
        name="org_venue_edit",
    ),
    path(
        "manage/venues/<int:pk>/delete/",
        views.organizer_venue_delete,
        name="org_venue_delete",
    ),
    # CRUD организатора: Заплывы
    path("manage/heats/", views.organizer_heat_list, name="org_heats"),
    path("manage/heats/add/", views.organizer_heat_create, name="org_heat_add"),
    path(
        "manage/heats/<int:pk>/edit/", views.organizer_heat_edit, name="org_heat_edit"
    ),
    path(
        "manage/heats/<int:pk>/delete/",
        views.organizer_heat_delete,
        name="org_heat_delete",
    ),
    # CRUD организатора: Тренеры
    path("manage/coaches/", views.organizer_coach_list, name="org_coaches"),
    path("manage/coaches/add/", views.organizer_coach_create, name="org_coach_add"),
    path(
        "manage/coaches/<int:pk>/edit/",
        views.organizer_coach_edit,
        name="org_coach_edit",
    ),
    path(
        "manage/coaches/<int:pk>/delete/",
        views.organizer_coach_delete,
        name="org_coach_delete",
    ),
    # CRUD организатора: Команды
    path("manage/teams/", views.organizer_team_list, name="org_teams"),
    path("manage/teams/add/", views.organizer_team_create, name="org_team_add"),
    path(
        "manage/teams/<int:pk>/edit/", views.organizer_team_edit, name="org_team_edit"
    ),
    path(
        "manage/teams/<int:pk>/delete/",
        views.organizer_team_delete,
        name="org_team_delete",
    ),
    # CRUD организатора: Спортсмены
    path("manage/athletes/", views.organizer_athlete_list, name="org_athletes"),
    path(
        "manage/athletes/add/", views.organizer_athlete_create, name="org_athlete_add"
    ),
    path(
        "manage/athletes/<int:pk>/edit/",
        views.organizer_athlete_edit,
        name="org_athlete_edit",
    ),
    path(
        "manage/athletes/<int:pk>/delete/",
        views.organizer_athlete_delete,
        name="org_athlete_delete",
    ),
    # CRUD организатора: Результаты / заявки
    path("manage/results/", views.organizer_result_list, name="org_results"),
    path("manage/results/add/", views.organizer_result_create, name="org_result_add"),
    path(
        "manage/results/<int:pk>/edit/",
        views.organizer_result_edit,
        name="org_result_edit",
    ),
    path(
        "manage/results/<int:pk>/delete/",
        views.organizer_result_delete,
        name="org_result_delete",
    ),
]
