from django.db import models

from django.db import models

class Member(models.Model):
  firstname = models.CharField(max_length=255)
  lastname = models.CharField(max_length=255)
  phonenum = models.IntegerField(null=True)

class Leaves_db(models.Model):
  name = models.CharField(max_length=255)
  num_of_leaves_taken = models.IntegerField(null=True)
  num_of_leaves_remaining = models.IntegerField(null=True)
  total_leaves = models.IntegerField(null=True)
  details = models.JSONField()
  team = models.CharField(max_length=255)
  manager = models.CharField(max_length=255)

class Calender(models.Model):
  holiday = models.CharField(max_length=255)
  day = models.CharField(max_length=255)
  date = models.CharField(max_length=255)
  holiday_type = models.CharField(max_length=255)

class Managers(models.Model):
  name = models.CharField(max_length=255)
  email_ID = models.CharField(max_length=255)

class Teams(models.Model):
  name = models.CharField(max_length=255)
