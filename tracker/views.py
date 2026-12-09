
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.db.models import Sum, Avg
from django.utils import timezone

from .models import FitnessRecord


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = UserCreationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to FitBloom!")
        return redirect("dashboard")

    return render(request, "tracker/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("dashboard")

    return render(request, "tracker/login.html", {"form": form})


def logout_view(request):
    if request.method == "POST":
        logout(request)

    return redirect("login")


@login_required
def dashboard(request):
    if request.method == "POST":
        try:
            weight = float(request.POST.get("weight"))
            height = float(request.POST.get("height"))
            steps = int(request.POST.get("steps"))
            duration = int(request.POST.get("duration"))

            if weight <= 0 or height <= 0:
                raise ValueError

            if not 0 <= steps <= 50000 or not 0 <= duration <= 300:
                raise ValueError

            bmi = round(weight / ((height / 100) ** 2), 2)
            calories = round((steps * 0.04) + (duration * 4.5), 2)

            FitnessRecord.objects.create(
                user=request.user,
                weight=weight,
                height=height,
                steps=steps,
                exercise_duration=duration,
                bmi=bmi,
                calories_burned=calories
            )

            messages.success(request, "Fitness record saved successfully!")
            return redirect("dashboard")

        except (ValueError, TypeError):
            messages.error(request, "Please enter valid fitness details.")

    user_records = FitnessRecord.objects.filter(user=request.user)

    records = user_records.order_by("-date")[:7]
    latest = user_records.order_by("-date").first()

    today = timezone.localdate()
    week_start = today - timedelta(days=6)

    weekly_records = user_records.filter(date__date__gte=week_start)

    stats = weekly_records.aggregate(
        total_calories=Sum("calories_burned"),
        total_steps=Sum("steps"),
        average_steps=Avg("steps"),
        average_bmi=Avg("bmi")
    )

    weekly_stats = {
        key: round(value or 0, 2)
        for key, value in stats.items()
    }

    weekly_history = list(
        weekly_records.order_by("date").values(
            "date", "calories_burned", "steps"
        )
    )

    return render(request, "tracker/dashboard.html", {
        "records": records,
        "latest": latest,
        "weekly_stats": weekly_stats,
        "weekly_history": weekly_history,
    })


@login_required
def edit_record(request, record_id):
    record = get_object_or_404(
        FitnessRecord, id=record_id, user=request.user
    )

    if request.method == "POST":
        try:
            weight = float(request.POST.get("weight"))
            height = float(request.POST.get("height"))
            steps = int(request.POST.get("steps"))
            duration = int(request.POST.get("duration"))

            if weight <= 0 or height <= 0:
                raise ValueError

            if not 0 <= steps <= 50000 or not 0 <= duration <= 300:
                raise ValueError

            record.weight = weight
            record.height = height
            record.steps = steps
            record.exercise_duration = duration
            record.bmi = round(weight / ((height / 100) ** 2), 2)
            record.calories_burned = round(
                (steps * 0.04) + (duration * 4.5), 2
            )
            record.save()

            messages.success(request, "Record updated successfully!")
            return redirect("dashboard")

        except (ValueError, TypeError):
            messages.error(request, "Please enter valid values.")

    return render(request, "tracker/edit_record.html", {
        "record": record
    })


@login_required
def delete_record(request, record_id):
    record = get_object_or_404(
        FitnessRecord, id=record_id, user=request.user
    )

    if request.method == "POST":
        record.delete()
        messages.success(request, "Record deleted successfully!")

    return redirect("dashboard")
