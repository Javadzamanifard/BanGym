from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

import random
from datetime import timedelta

from django_jalali.db import models as jmodels

class CustomUser(AbstractUser):
    GENDER_CHOICES =  (
        ('male', "مرد"),
        ('female', "زن"),
    )
    useable_password = models.BooleanField(default=False)
    fullname = models.CharField(max_length=150, blank=True, null=True, verbose_name='نام و نام خانوادگی')
    phone = models.CharField(max_length=11, unique=True, blank=True, null=True, verbose_name='شماره همراه')
    gender = models.CharField(max_length=6, choices=GENDER_CHOICES, blank=True, null=True, verbose_name='جنسیت')
    # birth_date = models.DateField(blank=True, null=True, verbose_name='تاریخ تولد')
    birth_date = jmodels.jDateField(blank=True, null=True, verbose_name='تاریخ تولد')
    is_phone_verified = models.BooleanField(default=False, verbose_name='فعال بودن')
    otp_code = models.CharField(max_length=4, blank=True, null=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    
    def otp_generator(self):
        otp = str(random.randint(1000, 9999))
        self.otp_code = otp
        self.otp_expiry = timezone.now() + timedelta(minutes=2)
        self.save()
        return otp
    
    def __str__(self):
        # return self.fullname if self.fullname else self.phone
        return self.fullname or self.phone or f"User {self.pk}" # When there are no users except admin to avoid the none error
