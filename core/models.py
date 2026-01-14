from django.db import models


class Company(models.Model):
    name = models.CharField(max_length=255)

    class Meta:
        verbose_name_plural = "companies"

    def __str__(self):
        return self.name


class Job(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    url = models.CharField(max_length=2048)

    def __str__(self):
        return str(self.company)


class ActivityType(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Activity(models.Model):
    activity_type = models.ForeignKey(ActivityType, on_delete=models.CASCADE)
    date = models.DateField()
    details = models.TextField()
    job = models.ForeignKey(Job, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = "activities"

    def __str__(self):
        return f"{self.activity_type} - {self.date}"
