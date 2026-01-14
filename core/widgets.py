from django import forms
from django.urls import reverse


class CompanyAutocompleteWidget(forms.Select):
    template_name = "admin/core/widgets/company_autocomplete.html"

    class Media:
        css = {
            "all": (
                "admin/css/vendor/select2/select2.css",
                "admin/css/autocomplete.css",
                "core/css/company_autocomplete.css",
            )
        }
        js = (
            "admin/js/vendor/select2/select2.full.js",
            "admin/js/jquery.init.js",
        )

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["autocomplete_url"] = reverse("company_autocomplete")
        return context
