from django import forms
from django.contrib import admin
from django.db.models import Count, Max, OuterRef, Subquery
from django.utils.html import format_html

from .models import Activity, ActivityType, Company, Job
from .widgets import CompanyAutocompleteWidget


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "job_count")
    search_fields = ("name",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_job_count=Count("job"))

    @admin.display(description="Jobs", ordering="_job_count")
    def job_count(self, obj):
        return obj._job_count


class CompanyDropdownFilter(admin.SimpleListFilter):
    title = "company"
    parameter_name = "company"
    template = "admin/core/dropdown_filter.html"

    def lookups(self, request, model_admin):
        companies = (
            Company.objects.filter(job__isnull=False)
            .annotate(job_count=Count("job"))
            .order_by("name")
        )
        return [(c.id, f"{c.name} ({c.job_count})") for c in companies]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(company_id=self.value())
        return queryset


class ActivityTypeDropdownFilter(admin.SimpleListFilter):
    title = "last activity type"
    parameter_name = "activity_type"
    template = "admin/core/dropdown_filter.html"

    def lookups(self, request, model_admin):
        activity_types = ActivityType.objects.annotate(
            job_count=Count("activity__job", distinct=True)
        ).order_by("name")
        return [(at.id, f"{at.name} ({at.job_count})") for at in activity_types]

    def queryset(self, request, queryset):
        if self.value():
            latest_activity = Activity.objects.filter(job=OuterRef("pk")).order_by("-date")
            return queryset.annotate(
                _filter_activity_type=Subquery(latest_activity.values("activity_type_id")[:1])
            ).filter(_filter_activity_type=self.value())
        return queryset


class JobAdminForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = "__all__"
        widgets = {
            "company": CompanyAutocompleteWidget(),
        }


class ActivityInline(admin.TabularInline):
    model = Activity
    extra = 1
    ordering = ("-date",)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    form = JobAdminForm
    list_display = ("company", "url_link", "last_activity", "last_activity_date")
    list_filter = (CompanyDropdownFilter, ActivityTypeDropdownFilter)
    search_fields = ("company__name", "url")
    ordering = ("-id",)
    inlines = [ActivityInline]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        latest_activity = Activity.objects.filter(job=OuterRef("pk")).order_by("-date")
        return qs.annotate(
            _last_activity_date=Max("activity__date"),
            _last_activity_type=Subquery(latest_activity.values("activity_type__name")[:1]),
        )

    @admin.display(description="URL")
    def url_link(self, obj):
        return format_html('<a href="{}" target="_blank">URL</a>', obj.url)

    @admin.display(description="Last Activity", ordering="_last_activity_type")
    def last_activity(self, obj):
        return obj._last_activity_type or "-"

    @admin.display(description="Last Activity Date", ordering="_last_activity_date")
    def last_activity_date(self, obj):
        return obj._last_activity_date or "-"


@admin.register(ActivityType)
class ActivityTypeAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("activity_type", "date", "job")
