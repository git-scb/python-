import requests
from bs4 import BeautifulSoup


def spider(cityname, realname, year, month):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0",
        "cookies": "__gads=ID=33ffd2b4e1a518bc:T=1777814085:RT=1778131681:S=ALNI_MZmhRq7lA5F9F3k3laa3rwEl3osfg; __gpi=UID=000013f3539529fd:T=1777814085:RT=1778131681:S=ALNI_MbmBAjgY2U_wX9XGJPDpmwYMgbH9A; __eoi=ID=96d26789d761e98f:T=1777814085:RT=1778131681:S=AA-AfjbtxAeypOumEJYa2EDyMe3f; ASP.NET_SessionId=k1ar21npiuk4efidzualw1lv; Hm_lvt_d26809c29069303b20c4de5135f3ff06=1777811788,1777812836,1778207686; Hm_lpvt_d26809c29069303b20c4de5135f3ff06=1778207686; HMACCOUNT=C5655E54B193A949",
    }
    url = f"https://www.tianqihoubao.com/aqi/{cityname}-{year}{month}.html"
    print(f"正在爬取: {url}")

    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        raise Exception(f"请求失败，状态码: {response.status_code}")

    return parse_response(realname, response.text)


def parse_response(realname, response):
    soup = BeautifulSoup(response, 'html.parser')
    tr = soup.find_all('tr')
    data_list = []

    for j in tr[1:]:  # 跳过表头
        td = j.find_all('td')
        data_dict = {
            'city': realname,
            'date': td[0].get_text().strip(),  # 日期
            'airQuality': td[1].get_text().strip(),  # 空气质量等级
            'AQI': td[2].get_text().strip(),
            'rank': td[3].get_text().strip(),
            'PM2.5': td[4].get_text().strip(),
            'PM10': td[5].get_text().strip(),
            'So2': td[6].get_text().strip(),
            'No2': td[7].get_text().strip(),
            'Co': td[8].get_text().strip(),
            'O3': td[9].get_text().strip(),
        }
        data_list.append(data_dict)

    return data_list
