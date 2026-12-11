from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ResponseForm
from .models import Response


def questionnaire_home(request):
    if request.method == "POST":
        form = ResponseForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Your response has been submitted.")
            return redirect("questionnaire_home")
    else:
        form = ResponseForm()

    return render(
        request,
        "questionnaire/questionnaire.html",
        {
            "form": form,
            "responses": Response.objects.all(),
        },
    )
