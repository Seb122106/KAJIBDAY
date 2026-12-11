from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from questionnaire.models import Response


@login_required(login_url='login')
def master_home(request):
    if not request.user.is_staff:
        return redirect('login')

    return render(
        request,
        'master/home.html',
        {'responses': Response.objects.select_related('card_theme').all()},
    )
