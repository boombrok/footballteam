from django.urls import path

from club import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("squad/", views.squad_list_view, name="squad_list"),
    path("squad/<int:pk>/", views.player_detail_view, name="player_detail"),
    path("matches/", views.match_list_view, name="match_list"),
    path("matches/<int:pk>/", views.match_detail_view, name="match_detail"),
    path("news/", views.news_list_view, name="news_list"),
    path("news/<slug:slug>/", views.news_detail_view, name="news_detail"),
    path("history/", views.history_view, name="history"),
]

