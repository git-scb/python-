import json
import os
import time
from datetime import datetime

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.hashers import make_password
from django.core.files.storage import FileSystemStorage
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import render, redirect

# Create your views here.
from Get_Qianfan import getQianFan
from home.models import UserInfo, AirQuality
from home.util import util, query_mysql
from home.util.web_spider import spider


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            request.session['uid'] = user.id
            request.session['uname'] = user.username
            request.session['avatar'] = user.avatar
            return JsonResponse({
                'status': '200',
                'msg': '登录成功',
                'redirect_url': '/home/index'
            })
        else:
            return JsonResponse({
                'status': '400',
                'msg': '用户名或密码错误'
            })
    return render(request, 'login.html')


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # 校验用户名是否存在
        if UserInfo.objects.filter(username=username).exists():
            return JsonResponse({'status': '500', 'msg': '用户名已存在'})

        # 校验邮箱是否存在
        if UserInfo.objects.filter(email=email).exists():
            return JsonResponse({'status': '500', 'msg': '邮箱已被注册'})

        # 创建用户
        UserInfo.objects.create(
            username=username,
            email=email,
            password=make_password(password)  # 密码加密
        )

        return JsonResponse({'status': '200', 'msg': '注册成功'})

    return render(request, 'register.html')


def index(request):
    yearList = util.getYearList()
    MonthList = util.getMonthList()
    DayList = util.getDayList()
    CityList = util.getCityList()

    name_list1, value_list1 = util.getNameValueList('part1')
    default_city = CityList[0] if CityList else None
    default_date = AirQuality.objects.latest('date').date if AirQuality.objects.exists() else None

    # 初始化数据
    air_quality_data = None
    if default_city and default_date:
        air_quality_data = AirQuality.objects.filter(
            city=default_city,
            date=default_date
        ).first()

    city_analysis_data = None
    if default_city:
        city_analysis_data = query_mysql.query(
            f"SELECT * FROM part2 WHERE city = '{default_city}'"
        )
        if city_analysis_data:
            city_analysis_data = {
                'avg_PM': city_analysis_data[0][1],
                'avg_PM10': city_analysis_data[0][2],
                'avg_So2': city_analysis_data[0][3],
                'avg_No2': city_analysis_data[0][4],
                'avg_Co': city_analysis_data[0][5],
                'avg_O3': city_analysis_data[0][6]
            }

    return render(request, 'index.html', {
        'yearList': yearList,
        'MonthList': MonthList,
        'DayList': DayList,
        'CityList': CityList,
        'name_list1': name_list1,
        'value_list1': value_list1,
        'default_air_quality': air_quality_data,
        'city_analysis_data': city_analysis_data,
        'default_city': default_city,
        'default_date': default_date
    })


def get_air_quality(request):
    city = request.GET.get('city')
    year = request.GET.get('year')
    month = request.GET.get('month')
    day = request.GET.get('day')

    try:
        date_str = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        air_quality = AirQuality.objects.filter(
            city=city,
            date=date_str
        ).first()

        if air_quality:
            data = {
                'status': 'success',
                'data': {
                    'airQuality': air_quality.airQuality,
                    'AQI': air_quality.AQI,
                    'PM': air_quality.PM,
                    'PM10': air_quality.PM10,
                    'So2': air_quality.So2,
                    'No2': air_quality.No2,
                    'Co': air_quality.Co,
                    'O3': air_quality.O3
                }
            }
        else:
            data = {'status': 'error', 'message': '未找到数据'}
    except Exception as e:
        data = {'status': 'error', 'message': str(e)}

    return JsonResponse(data)


def get_city_analysis(request):
    city = request.GET.get('city')

    try:
        analysis_data = query_mysql.query(
            f"SELECT * FROM part2 WHERE city = '{city}'"
        )

        if analysis_data:
            data = {
                'status': 'success',
                'data': {
                    'avg_PM': analysis_data[0][1],
                    'avg_PM10': analysis_data[0][2],
                    'avg_So2': analysis_data[0][3],
                    'avg_No2': analysis_data[0][4],
                    'avg_Co': analysis_data[0][5],
                    'avg_O3': analysis_data[0][6]
                }
            }
        else:
            data = {'status': 'error', 'message': '未找到数据'}
    except Exception as e:
        data = {'status': 'error', 'message': str(e)}

    return JsonResponse(data)


def data_list(request):
    # 获取搜索和筛选参数
    search_city = request.GET.get('city', '')
    search_year = request.GET.get('year', '')
    search_quality = request.GET.get('airQuality', '')

    # 查询数据
    data = AirQuality.objects.all()

    if search_city:
        data = data.filter(city__icontains=search_city)
    if search_year:
        data = data.filter(year=search_year)
    if search_quality:
        data = data.filter(airQuality__icontains=search_quality)

    # 分页
    paginator = Paginator(data, 10)  # 每页 10 条
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # 传递到模板
    context = {
        'page_obj': page_obj,
        'search_city': search_city,
        'search_year': search_year,
        'search_quality': search_quality,
    }
    return render(request, 'data_list.html', context)


def changeInfo(request):
    if not request.session.get('uid'):
        return redirect('home:login')

    try:
        user = UserInfo.objects.get(id=request.session.get('uid'))
    except UserInfo.DoesNotExist:
        return redirect('home:login')

    if request.method == 'POST':
        # 更新基本信息
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)

        # 处理头像上传
        if 'avatar' in request.FILES:
            avatar = request.FILES['avatar']
            fs = FileSystemStorage()

            # 生成唯一文件名
            timestamp = int(time.time())
            filename = f'avatars/user_{user.id}_{timestamp}_{avatar.name}'

            # 删除旧头像
            if user.avatar:
                old_path = os.path.join(settings.MEDIA_ROOT, user.avatar)
                if os.path.exists(old_path):
                    os.remove(old_path)

            # 保存新头像
            saved_path = fs.save(filename, avatar)
            user.avatar = saved_path  # 存储相对路径
            request.session['avatar'] = saved_path  # 更新session

        user.save()
        messages.success(request, '个人信息更新成功！')
        return redirect('home:index')

    content = {
        'user': user,
    }
    return render(request, 'changeInfo.html', content)


def logout(request):
    request.session.clear()

    return redirect('home:login')


def part1(request):
    cityList = util.getCityList()
    yearList = util.getYearList()

    # 默认值（有列表就取第一个，否则为空字符串）
    default_city = cityList[0] if cityList else ''
    default_year = yearList[0] if yearList else ''

    # 获取用户选择
    selected_city = request.POST.get('city', default_city)
    selected_year = request.POST.get('year', default_year)

    # 通用查询函数
    def fetch_data(table, city, year):
        sql = f"SELECT * FROM {table} WHERE city='{city}' AND year={year}"
        res = query_mysql.query(sql)
        return (
            [row[2] for row in res],  # month_list
            [row[3] for row in res],  # max_list
            [row[4] for row in res],  # min_list
        )

    # 查询 part3 数据
    month_list1, max_aqi_list1, min_aqi_list1 = fetch_data('part3', selected_city, selected_year)

    # 查询 part4 数据
    month_list2, max_pm_list, min_pm10_list = fetch_data('part4', selected_city, selected_year)

    context = {
        'cityList': cityList,
        'yearList': yearList,
        'default_city': selected_city,
        'default_year': int(selected_year),
        'month_list1': month_list1,
        'max_aqi_list1': max_aqi_list1,
        'min_aqi_list1': min_aqi_list1,
        'month_list2': month_list2,
        'max_pm_list': max_pm_list,
        'min_pm10_list': min_pm10_list,
    }
    return render(request, 'part1.html', context)


def part2(request):
    cityList = util.getCityList()
    yearList = util.getYearList()
    monthList = util.getMonthList()

    # 设置默认值
    default_city = cityList[0] if cityList else ''
    default_year = yearList[0] if yearList else ''
    default_month = monthList[0] if monthList else ''

    # 获取表单数据或使用默认值
    selected_city = request.POST.get('city', default_city)
    selected_year = request.POST.get('year', default_year)
    selected_month = request.POST.get('month', default_month)

    # 查询数据
    sql1 = f"select * from part10 where city = '{selected_city}' and year= {selected_year} and month = {selected_month}"
    res = query_mysql.query(sql1)

    day_list = [i[3] for i in res]
    aqi_list = [i[4] for i in res]
    rank_list = [i[5] for i in res]

    sql2 = f"select * from part5 where city = '{selected_city}' and year = {selected_year}"
    res = query_mysql.query(sql2)
    result = []
    for i in res:
        result.append({"value": i[2], "name": i[3]})

    context = {
        'cityList': cityList,
        'yearList': yearList,
        'monthList': monthList,
        'default_city': selected_city,
        'default_year': int(selected_year),
        'default_month': int(selected_month),
        'day_list': day_list,
        'aqi_list': aqi_list,
        'rank_list': rank_list,
        'result': result,
    }
    return render(request, 'part2.html', context)


def part3(request):
    sql1 = 'select * from part6'
    res1 = query_mysql.query(sql1)
    name_list1 = [i[0] for i in res1]
    maxSo2_list1 = [i[1] for i in res1]
    maxNo2_list1 = [i[2] for i in res1]

    sql2 = 'select * from part7'
    res2 = query_mysql.query(sql2)
    result1 = [{"value": i[1], "name": i[0]} for i in res2]

    sql3 = 'select * from part8'
    res3 = query_mysql.query(sql3)
    result2 = [{"value": i[1], "name": i[0]} for i in res3]
    content = {
        'name_list1': name_list1,
        'maxSo2_list1': maxSo2_list1,
        'maxNo2_list1': maxNo2_list1,
        'result1': result1,
        'result2': result2,
    }

    return render(request, 'part3.html', content)


def part4(request):
    yearList = util.getYearList()
    monthList = util.getMonthList()

    default_year = yearList[0] if yearList else ''
    default_month = monthList[0] if monthList else ''
    selected_year = request.POST.get('year', default_year)
    selected_month = request.POST.get('month', default_month)

    sql = f"select * from part9 where year={selected_year} and month={selected_month}"
    res = query_mysql.query(sql)
    result = [{"name": i[0], "value": round(i[3], 0)} for i in res]

    content = {
        'yearList': yearList,
        'monthList': monthList,
        'default_year': int(selected_year),
        'default_month': int(selected_month),
        'result': result,

    }
    return render(request, 'part4.html', content)


from predict import predict


def forecast(request):
    if request.method == 'POST':
        try:
            # 获取表单数据
            pm25 = float(request.POST.get('pm25'))
            so2 = float(request.POST.get('so2'))
            no2 = float(request.POST.get('no2'))
            season = request.POST.get('season')
            pm10 = float(request.POST.get('pm10'))
            co = float(request.POST.get('co'))

            # 调用预测函数
            result = predict(pm25, so2, no2, pm10, co, season)

            return JsonResponse({'status': 'success', 'result': result})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return render(request, 'forecast.html')


from xpinyin import Pinyin

p = Pinyin()


def get_qianfan(request):
    if request.method == 'POST':
        # 获取用户选择的城市
        city = request.POST.get('city')
        city_pinyin = p.get_pinyin(city).replace('-', '')

        # 获取当前日期
        today = datetime.today()
        year, month = today.year, today.month

        try:
            # 调用爬虫（不再写入文件，直接返回数据）
            air_quality_data = spider(city_pinyin, city, year, f"{month:02d}")
            print(air_quality_data)
            # 将数据转为字符串供AI分析
            data_str = json.dumps(air_quality_data, ensure_ascii=False)

            # 调用AI分析
            ai_response = getQianFan(data_str)

            return render(request, 'get_qianfan.html', {
                'cityList': util.getCityList(),
                'ai_response': ai_response['response'],
                'selected_city': city
            })

        except Exception as e:
            return render(request, 'get_qianfan.html', {
                'cityList': util.getCityList(),
                'error': f"获取数据失败: {str(e)}"
            })

    else:
        # GET请求：显示城市选择表单
        return render(request, 'get_qianfan.html', {
            'cityList': util.getCityList()
        })
