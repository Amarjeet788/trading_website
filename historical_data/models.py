from django.db import models

# Create your models here.
class HistoricalData(models.Model):
    symbol = models.CharField(max_length=5)
    timeframe = models.CharField(max_length=3)
    timestamp = models.IntegerField()
    c_open = models.IntegerField()
    c_close = models.IntegerField()
    c_high = models.IntegerField()
    c_low = models.IntegerField()
    c_volume = models.IntegerField()


    def __str__(self):
        return self.symbol + self.timeframe

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['symbol', 'timeframe', 'timestamp'], 
                name='unique_data_item',
            ),
        ]