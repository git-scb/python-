# coding:utf8

import pandas as pd
import pymysql
from datetime import datetime


class AirDataAnalysis:
    def __init__(self):
        # 初始化MySQL连接
        self.conn = pymysql.connect(
            host='localhost',
            user='root',
            password='123456',
            database='dj_air_quality',
            charset='utf8'
        )

        # 读取CSV数据
        self.df = pd.read_csv('data.csv',
                              names=['city', 'date', 'airQuality', 'AQI', 'rank', 'PM', 'PM10', 'So2', 'No2', 'Co',
                                     'O3', 'year', 'month'], encoding='utf-8')
        # print(self.df)
        # 数据预处理
        self._preprocess_data()

    def _preprocess_data(self):
        """数据预处理"""
        # 数据去重
        # self.df.drop_duplicates(inplace=True)

        # 处理空值
        # self.df.dropna(inplace=True)

        # 转换日期格式
        self.df['date'] = pd.to_datetime(self.df['date'])
        self.df['year'] = self.df['date'].dt.year
        self.df['month'] = self.df['date'].dt.month
        print(self.df)

    def save_to_mysql(self, table_name):
        """将数据保存到MySQL"""
        with self.conn.cursor() as cursor:
            # 插入数据（显式指定列名，跳过自动生成的id字段）
            for _, row in self.df.iterrows():
                insert_sql = f"""
                INSERT INTO {table_name} (
                    city, date, airQuality, AQI, `rank`, 
                    PM, PM10, So2, No2, Co, O3, year, month
                ) VALUES (
                    %s, %s, %s, %s, %s, 
                    %s, %s, %s, %s, %s, %s, %s, %s
                )
                """
                cursor.execute(insert_sql, (
                    row['city'],
                    row['date'].strftime('%Y-%m-%d'),
                    row['airQuality'],
                    row['AQI'],
                    row['rank'],
                    row['PM'],
                    row['PM10'],
                    row['So2'],
                    row['No2'],
                    row['Co'],
                    row['O3'],
                    row['year'],
                    row['month']
                ))

            self.conn.commit()

    def close(self):
        """关闭数据库连接"""
        self.conn.close()


if __name__ == '__main__':
    analyzer = AirDataAnalysis()

    # 保存原始数据
    analyzer.save_to_mysql('aqi_data')

    analyzer.close()
    print("数据分析和存储完成")
