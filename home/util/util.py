import os
import django
from home.util import query_mysql

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'air_quality.settings')
django.setup()

from django.db.models.functions import ExtractYear, ExtractMonth, ExtractDay
from home.models import AirQuality


def getYearList():
    """
    从 date 字段中提取年份列表（按降序排列）
    返回格式示例: [2023, 2022, 2021, ...]
    """
    return list(
        AirQuality.objects
            .annotate(extracted_year=ExtractYear('date'))
            .values_list('extracted_year', flat=True)
            .distinct()
            .order_by('-extracted_year')
    )


def getMonthList():
    """
    从 date 字段中提取月份列表（按降序排列）
    返回格式示例: [12, 11, 10, ..., 1]
    """
    return list(
        AirQuality.objects
            .annotate(extracted_month=ExtractMonth('date'))
            .values_list('extracted_month', flat=True)
            .distinct()
            .order_by('-extracted_month')
    )


def getDayList():
    """
    从 date 字段中提取日期列表（按降序排列）
    如果指定了 year 和 month，则只返回该年份和月份的日期列表
    返回格式示例: [31, 30, 29, ..., 1]
    """
    return list(
        AirQuality.objects
            .annotate(extracted_day=ExtractDay('date'))
            .values_list('extracted_day', flat=True)
            .distinct()
            .order_by('-extracted_day')
    )


def getCityList():
    """
    从数据库中获取城市的去重列表
    :return: ['北京','上海',......]
    """
    return list(
        AirQuality.objects
            .values_list('city', flat=True)
            .distinct()
            .order_by('city')
    )


def getNameValueList(table_name):
    sql = f'select * from {table_name}'
    res = query_mysql.query(sql)
    name_list = [i[0] for i in res]
    value_list = [round(i[1], 2) for i in res]
    return name_list, value_list


def getValueNameDict(table_name):
    sql = f'select * from {table_name}'
    res = query_mysql.query(sql)
    data_list = []
    for i in res:
        data_list.append({"value": round(i[1], 2), "name": i[0]})

    return data_list


def getairdata():
    sql = 'select * from aqi_data'
    res = query_mysql.query(sql)
    return res
