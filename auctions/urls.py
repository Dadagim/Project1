from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("add_watchlist", views.add_watchlist, name="add_watchlist"),
    path("bid/<int:listing_id>", views.bid, name="bid"),
    path("category_search", views.category_search, name="category_search"),
    path("filter_category/<int:category_id>", views.filter_category, name="filter_category"),
    path("close_lsiting", views.close_listing, name="close_listing"),
    path("winner/<int:listing_id>", views.winner, name="winner"),
    path("closed-listings", views.closed_listing, name="closed_listing"),
    path("create_listing", views.create_listing, name="create_listing"),
    path('details/<int:pk>', views.detail, name="details"),
    path("delete_comment/<int:comment_id>", views.delete_comment, name="delete_comment"),
    path("delete_listing/<int:listing_id>", views.delete_listing, name="delete_listing"),
    path("leave_comment/<int:listing_id>", views.leave_comment, name="leave_comment"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("remove-watchlist", views.remove, name="remove_watchlist"),
    path("update_listing/<int:listing_id>", views.update_listing, name="update_listing"),
    path("watchlist" , views.watch_lists, name="watch_lists"),
]
