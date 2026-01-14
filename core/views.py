import json

from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Company


@staff_member_required
@require_http_methods(["GET", "POST"])
def company_autocomplete(request):
    if request.method == "POST":
        data = json.loads(request.body)
        name = data.get("name", "").strip()
        if name:
            company, created = Company.objects.get_or_create(name=name)
            return JsonResponse({"id": company.id, "name": company.name})
        return JsonResponse({"error": "Name is required"}, status=400)

    term = request.GET.get("term", "")
    companies = Company.objects.filter(name__icontains=term)[:20]
    results = [{"id": c.id, "text": c.name} for c in companies]
    return JsonResponse({"results": results})
