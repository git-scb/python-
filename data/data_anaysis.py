import pandas as pd
from sqlalchemy import create_engine
import pymysql

# 创建MySQL连接
engine = create_engine("mysql+pymysql://root:123456@localhost:3306/dj_air_quality")

# 读取数据
df = pd.read_sql_table("aqi_data", engine)
# 预处理日期字段
df["date"] = pd.to_datetime(df["date"])
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month


def part1():
    """需求一 城市平均AQI"""
    result = df.groupby("city")["AQI"].mean().reset_index(name="avg_AQI")
    result = result.sort_values("avg_AQI", ascending=False)
    result.to_sql("part1", engine, if_exists="replace", index=False)
    return result


def part2():
    """需求二 各气体平均值"""
    result = df.groupby("city").agg({
        "PM": "mean",
        "PM10": "mean",
        "So2": "mean",
        "No2": "mean",
        "Co": "mean",
        "O3": "mean"
    }).reset_index()
    result.columns = ["city", "avg_PM", "avg_PM10", "avg_So2", "avg_No2", "avg_Co", "avg_O3"]
    result.to_sql("part2", engine, if_exists="replace", index=False)
    return result


def part3():
    """需求三 年度空气质量分析"""
    result = df.groupby(["city", "year", "month"])["AQI"].agg(["max", "min"]).reset_index()
    result.columns = ["city", "year", "month", "max_AQI", "min_AQI"]
    result.to_sql("part3", engine, if_exists="replace", index=False)
    return result


def part4():
    """需求四 每月PM和PM10平均值"""
    result = df.groupby(["city", "year", "month"]).agg({
        "PM": "mean",
        "PM10": "mean"
    }).reset_index()
    result.columns = ["city", "year", "month", "max_PM", "min_PM10"]
    result.to_sql("part4", engine, if_exists="replace", index=False)
    return result


def part5():
    """需求五 优质空气天数统计"""
    df["greatAir"] = df["AQI"] < 50
    result = df.groupby(["city", "year", "month"])["greatAir"].sum().reset_index(name="greatAirCount")
    result.to_sql("part5", engine, if_exists="replace", index=False)
    return result


def part6():
    """需求六 So2和No2最大值"""
    result = df.groupby("city").agg({
        "So2": "max",
        "No2": "max"
    }).reset_index()
    result.columns = ["city", "max_So2", "max_No2"]
    result.to_sql("part6", engine, if_exists="replace", index=False)
    return result


def part7():
    """需求七 Co浓度分类统计"""
    bins = [0, 0.25, 0.5, 0.75, 1.0, float('inf')]
    labels = ['0-0.25', '0.25-0.5', '0.5-0.75', '0.75-1', '1以上']
    df["Co_category"] = pd.cut(df["Co"], bins=bins, labels=labels)
    result = df.groupby("Co_category").size().reset_index(name="Co_count")
    result.to_sql("part7", engine, if_exists="replace", index=False)
    return result


def part8():
    """需求八 O3浓度分类统计"""
    bins = [0, 25, 50, 75, 100, float('inf')]
    labels = ['0-25', '25-50', '50-75', '75-100', '100以上']
    df["O3_category"] = pd.cut(df["O3"], bins=bins, labels=labels)
    result = df.groupby("O3_category").size().reset_index(name="O3_count")
    result.to_sql("part8", engine, if_exists="replace", index=False)
    return result


def part9():
    """需求九 每月平均AQI"""
    result = df.groupby(["city", "year", "month"])["AQI"].mean().reset_index(name="month_AQI")
    result.to_sql("part9", engine, if_exists="replace", index=False)
    return result


def part10():
    df['date'] = pd.to_datetime(df['date'])
    df['day'] = df['date'].dt.day
    data = df[['city', 'year', 'month', 'day', 'AQI', 'rank']]
    print(data)
    data.to_sql("part10", engine, if_exists='replace', index=False)


if __name__ == '__main__':
    part1()
    part2()
    part3()
    part4()
    part5()
    part6()
    part7()
    part8()
    part9()
    part10()
