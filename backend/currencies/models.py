from django.db import models


class ExchangeRate(models.Model):
    code = models.CharField(max_length=3, db_index=True)
    name = models.CharField(max_length=128)
    rate = models.DecimalField(max_digits=12, decimal_places=4)
    effective_date = models.DateField(db_index=True)
    table = models.CharField(max_length=8, default="A")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("code", "effective_date", "table")
        ordering = ["-effective_date", "code"]

    def __str__(self) -> str:
        return f"{self.code} {self.effective_date} = {self.rate}"
