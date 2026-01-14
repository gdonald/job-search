#!/usr/bin/env python
import csv
import os
import sys
from datetime import datetime
from pathlib import Path

import django

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "job_search.settings")
django.setup()

from core.models import Activity, ActivityType, Company, Job

applied_type = ActivityType.objects.get(name="Applied")
update_type = ActivityType.objects.get(name="Update")
no_thanks_type = ActivityType.objects.get(name="No Thanks")

with open(Path(__file__).resolve().parent / "jobs.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        company_name = row["Company"].strip()
        if not company_name:
            continue

        applied_date = row["Applied"].strip()
        result_date = row["Result"].strip()
        result_details = row["Result Details"].strip()
        url = row["URL"].strip()

        company, _ = Company.objects.get_or_create(name=company_name)

        job, created = Job.objects.get_or_create(
            company=company,
            url=url,
        )

        if created and applied_date:
            Activity.objects.get_or_create(
                job=job,
                activity_type=applied_type,
                date=datetime.strptime(applied_date, "%Y-%m-%d").date(),
                defaults={"details": ""},
            )

        if result_date and result_details:
            Activity.objects.get_or_create(
                job=job,
                activity_type=no_thanks_type,
                date=datetime.strptime(result_date, "%Y-%m-%d").date(),
                defaults={"details": result_details},
            )
        elif result_details:
            Activity.objects.get_or_create(
                job=job,
                activity_type=update_type,
                date=datetime.strptime(applied_date, "%Y-%m-%d").date(),
                defaults={"details": result_details},
            )

print("Import complete!")
