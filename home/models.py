from django.contrib.auth.models import AbstractUser
from django.db import models


# Create your models here.


class AirQuality(models.Model):
    """空气质量数据模型"""
    city = models.CharField('城市', max_length=50)
    date = models.DateField('日期')
    airQuality = models.CharField('空气质量', max_length=50)
    AQI = models.IntegerField('AQI指数')
    rank = models.CharField('排名', max_length=50)
    PM = models.IntegerField('PM2.5')
    PM10 = models.IntegerField('PM10')
    So2 = models.IntegerField('二氧化硫')
    No2 = models.IntegerField('二氧化氮')
    Co = models.FloatField('一氧化碳')
    O3 = models.IntegerField('臭氧')
    year = models.IntegerField('年份')
    month = models.IntegerField('月份')

    class Meta:
        db_table = 'aqi_data'
        verbose_name = '空气质量数据'
        verbose_name_plural = '空气质量数据'
        ordering = ['-date']

    def __str__(self):
        return f"{self.city}({self.date})空气质量:{self.airQuality}"


class UserInfo(AbstractUser):
    """
    用户信息模型
    """
    # 头像URL字段
    avatar = models.CharField(
        '头像URL',
        max_length=255,
        blank=True,
        default='',
        help_text='用户头像的URL地址'
    )

    # 时间戳
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户管理'
        ordering = ['-created_at']
        db_table = 'userinfo'

    def __str__(self):
        return self.username
