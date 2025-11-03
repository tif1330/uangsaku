from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Expense(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses', verbose_name="User", null=True)
    description = models.CharField(max_length=200, verbose_name="Deskripsi")
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Jumlah (Rp)")
    date = models.DateField(default=timezone.now, verbose_name="Tanggal")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.user.username if self.user else 'Unknown'} - {self.description} - Rp {self.amount} ({self.date})"