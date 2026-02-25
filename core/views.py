from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import TodoForm
from .models import Todo


def _is_htmx(request) -> bool:
    # Turvallinen tarkistus: header olemassa = htmx-pyyntö
    return request.headers.get("HX-Request") is not None


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def home(request):
    # Create (htmx tai normaali)
    if request.method == "POST":
        form = TodoForm(request.POST)
        if form.is_valid():
            todo = form.save(commit=False)
            todo.user = request.user
            todo.save()

            if _is_htmx(request):
                # Palautetaan vain yksi <li>
                return render(request, "core/_todo_item.html", {"todo": todo})

            messages.success(request, f"Lisätty: {todo.title}")
            return redirect("home")
    else:
        form = TodoForm()

    # Read + filter
    flt = request.GET.get("filter", "all")  # all | active | done
    qs = Todo.objects.filter(user=request.user)

    if flt == "active":
        qs = qs.filter(completed=False)
    elif flt == "done":
        qs = qs.filter(completed=True)

    todos = qs.order_by("completed", "-created_at")

    return render(
        request,
        "core/home.html",
        {"todos": todos, "form": form, "filter": flt},
    )


@login_required
@require_GET
def todo_item(request, todo_id):
    # Peruuta-nappi palauttaa normaalin rivin takaisin
    todo = get_object_or_404(Todo, id=todo_id, user=request.user)
    return render(request, "core/_todo_item.html", {"todo": todo})


@login_required
@require_POST
def toggle_todo(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id, user=request.user)
    todo.completed = not todo.completed
    todo.save()

    if _is_htmx(request):
        return render(request, "core/_todo_item.html", {"todo": todo})

    messages.info(request, f"Päivitetty: {todo.title}")
    return redirect(request.META.get("HTTP_REFERER", "/"))


@login_required
@require_http_methods(["GET", "POST"])
def edit_todo(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id, user=request.user)

    if request.method == "POST":
        form = TodoForm(request.POST, instance=todo)
        if form.is_valid():
            form.save()

            if _is_htmx(request):
                # Tallenna inline: palauta normaali rivi
                return render(request, "core/_todo_item.html", {"todo": todo})

            messages.success(request, "Muutokset tallennettu.")
            return redirect("home")
    else:
        form = TodoForm(instance=todo)

    if _is_htmx(request):
        # Muokkaa inline: palauta muokkausformirivi
        return render(request, "core/_todo_edit_form.html", {"form": form, "todo": todo})

    # Fallback: jos joku avaa /edit/<id>/ suoraan selaimessa
    return render(request, "core/edit.html", {"form": form, "todo": todo})


@login_required
@require_http_methods(["GET", "POST"])
def delete_todo(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id, user=request.user)

    if request.method == "POST":
        title = todo.title
        todo.delete()

        if _is_htmx(request):
            # hx-swap outerHTML ja tyhjä response = rivi katoaa
            return HttpResponse("")

        messages.warning(request, f"Poistettu: {title}")
        return redirect("home")

    # Fallback: jos menet GETillä suoraan delete-URLiin
    return render(request, "core/confirm_delete.html", {"todo": todo})