from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify

from accounts.models import CustomUser 

from ckeditor.fields import RichTextField


# --- CHOICES ---
class Specialty(models.TextChoices):
    BODYBUILDING = 'BD', _('بدنسازی')
    YOGA = 'YG', _('یوگا')
    CARDIO = 'CR', _('کاردیو')
    NUTRITION = 'NT', _('تغذیه')
    FITNESS = 'FT', _('فیتنس')
    # ... می توانید موارد بیشتری اضافه کنید


class Coach(models.Model):
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='coach_profile',
        verbose_name='حساب کاربری'
    )
    specialty = models.CharField(
        max_length=2,
        choices=Specialty.choices,
        default=Specialty.FITNESS,
        verbose_name='تخصص اصلی'
    )
    descriptions = RichTextField()
    hourly_rate = models.DecimalField(
        max_digits=8, 
        decimal_places=0, 
        default=0,
        verbose_name='هزینه ساعتی (تومان)'
    )
    is_available = models.BooleanField(
        default=True, 
        verbose_name='وضعیت فعال بودن'
    )
    average_rating = models.DecimalField(
        max_digits=2, 
        decimal_places=1, 
        default=0.0,
        verbose_name='میانگین امتیاز'
    )
    slug = models.SlugField(
        unique=True, 
        max_length=255, 
        allow_unicode=True,
        verbose_name='اسلاگ آدرس'
    )
    
    def save(self, *args, **kwargs):
        if not self.slug:
            full_name = self.user.fullname or self.user.username
            self.slug = slugify(full_name, allow_unicode=True)
            original_slug = self.slug
            counter = 1
            while Coach.objects.filter(slug=self.slug).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.user.get_full_name() or f"Coach {self.user.username}"
    
    
    class Meta:
        verbose_name = 'مربی'
        verbose_name_plural = 'مربیان'