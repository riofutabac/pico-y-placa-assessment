import json

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from core.forms import CirculationForm
from core.models import Consulta
from core.services import check_circulation


def _save_query(cleaned_data: dict, result: dict) -> None:
    Consulta.objects.create(
        plate=result["plate_normalized"],
        date=cleaned_data["date"],
        time=cleaned_data["time"],
        can_circulate=result["can_circulate"] or False,
        reason=result["reason"] or "",
    )


def index(request):
    form = CirculationForm(request.POST or None)
    is_htmx = bool(request.headers.get("HX-Request"))

    if request.method == "POST":
        if form.is_valid():
            result = check_circulation(
                form.cleaned_data["plate"],
                form.cleaned_data["date"],
                form.cleaned_data["time"],
            )
            _save_query(form.cleaned_data, result)
            if is_htmx:
                return render(request, "core/partials/result.html", {"result": result})
            return render(request, "core/index.html", {"form": form, "result": result})

        if is_htmx:
            return render(request, "core/partials/form_errors.html", {"form": form})

    return render(request, "core/index.html", {"form": form})



@csrf_exempt
def api_check(request):
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido."}, status=405)
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON inválido."}, status=400)
    form = CirculationForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    result = check_circulation(
        form.cleaned_data["plate"],
        form.cleaned_data["date"],
        form.cleaned_data["time"],
    )
    return JsonResponse(result)
