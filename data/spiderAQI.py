
import csv
import time
import random
import requests
from bs4 import BeautifulSoup


class AqiSpider:
    def __init__(self, cityname, realname):
        self.cityname = cityname
        self.realname = realname
        self.headers = {
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36 Edg/148.0.0.0'
        }

        # 文件初始化
        import os
        file_exists = os.path.exists('data.csv')
        self.f = open('data.csv', 'a', encoding='utf-8-sig', newline='')
        self.writer = csv.DictWriter(self.f, fieldnames=[
            'city',
            'date',
            'airQuality',
            'AQI',
            'rank',
            'PM2.5',
            'PM10',
            'So2',
            'No2',
            'Co',
            'O3',
        ])
        if not file_exists:
            self.writer.writeheader()

    def send_request(self, year, month):
        # 关键：使用 https 而不是 http
        url = f'https://www.tianqihoubao.com/aqi/{self.cityname}-{year}{month:02d}.html'

        try:
            resp = requests.get(url, headers=self.headers, timeout=30)
            print(f"响应状态码:{resp.status_code}")

            if resp.status_code == 200:
                self.parse_resp(resp.text)
            else:
                print(f"请求失败，状态码：{resp.status_code}")
        except Exception as e:
            print(f"错误: {e}")

        # 礼貌延迟
        time.sleep(random.uniform(2, 4))

    def parse_resp(self, resp):
        soup = BeautifulSoup(resp, 'html.parser')
        tr = soup.find_all('tr')
        for d in tr[1:]:
            td = d.find_all('td')
            if len(td) < 10:
                continue

            Date = td[0].get_text().strip()  # 日期
            AQI = td[1].get_text().strip()  # AQI ← 修正
            Quality_level = td[2].get_text().strip()  # 等级 ← 修正
            AQI_rank = td[3].get_text().strip()  # 排名
            PM25 = td[4].get_text().strip()
            PM10 = td[5].get_text().strip()
            SO2 = td[6].get_text().strip()
            NO2 = td[7].get_text().strip()
            CO = td[8].get_text().strip()
            O3 = td[9].get_text().strip()

            print(Date, Quality_level, AQI, AQI_rank, PM25, PM10, SO2, NO2, CO, O3)

            data_dict = {
                'city': self.realname,
                'date': Date,
                'airQuality': Quality_level,  # 注意键名不变
                'AQI': AQI,
                'rank': AQI_rank,
                'PM2.5': PM25,
                'PM10': PM10,
                'So2': SO2,
                'No2': NO2,
                'Co': CO,
                'O3': O3,
            }
            self.save_data(data_dict)

    def save_data(self, data_dict):
        """存储数据"""
        self.writer.writerow(data_dict)
        print('存入成功')

    def run(self):
        for year in range(2022, 2027):
            for month in range(1, 13):
                print(f"正在爬取{self.realname} {year}年{month}月的数据")
                self.send_request(year, month)
                # 每个月之间增加延迟
                time.sleep(random.uniform(3, 5))


if __name__ == '__main__':
    cityList = ['shanghai', 'nanjing', 'changzhou', 'hangzhou', 'wenzhou',
                'huzhou', 'jiaxing', 'shaoxing', 'hefei', 'maanshan',
                'anqing', 'bozhou']
    nameList = ['上海', '南京', '常州', '杭州', '温州', '湖州', '嘉兴',
                '绍兴', '合肥', '马鞍山', '安庆', '亳州']
    city_dict = dict(zip(cityList, nameList))

    for k, v in city_dict.items():
        AS = AqiSpider(k, v)
        AS.run()