from django.db import models

from django.db import models

class Leaves_db(models.Model):
  real_name = models.CharField(max_length=255)
  name = models.CharField(max_length=255)
  num_of_leaves_taken = models.DecimalField(max_digits=10, decimal_places=2)
  num_of_leaves_remaining = models.DecimalField(max_digits=10, decimal_places=2)
  total_leaves = models.DecimalField(max_digits=10, decimal_places=2)
  details = models.JSONField()
  team = models.CharField(max_length=255)
  manager = models.CharField(max_length=255)
  wfh_info = models.JSONField()
  comp_off_info = models.JSONField()
  temp_id_info = models.JSONField()

class Username_password(models.Model):
  username = models.CharField(max_length=255)
  password = models.CharField(max_length=255)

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