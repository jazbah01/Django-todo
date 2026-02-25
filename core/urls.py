from django.urls import path
from .views import (
    home,
    toggle_todo,
    delete_todo,
    edit_todo,
    todo_item,
    signup,
)

urlpatterns = [
    path("", home, name="home"),

    path("signup/", signup, name="signup"),

    path("item/<int:todo_id>/", todo_item, name="todo_item"),
    path("edit/<int:todo_id>/", edit_todo, name="edit_todo"),
    path("toggle/<int:todo_id>/", toggle_todo, name="toggle_todo"),
    path("delete/<int:todo_id>/", delete_todo, name="delete_todo"),
]