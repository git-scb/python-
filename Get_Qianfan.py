import json

from openai import OpenAI
from config import Config


def getQianFan(air_quality_data):
    # 解析 JSON 字符串为 Python 对象
    try:
        data = json.loads(air_quality_data)
    except json.JSONDecodeError as e:
        return {'response': f"数据解析失败: {str(e)}"}

    client = OpenAI(
        base_url='https://qianfan.baidubce.com/v2',
        api_key=Config.API_KEY,
        default_headers={"appid": Config.APP_ID}
    )

    system_prompt = """
    你是一个专业的空气质量数据分析与预测系统。请根据提供的JSON格式的空气质量数据进行分析：
    1. 总结过去一个月的空气质量趋势（AQI、PM2.5等关键指标）。
    2. 预测未来3天的空气质量（基于历史规律）。
    3. 提供改善空气质量的建议（如减少外出、佩戴口罩等）。
    请注意：
    - 使用纯文本格式，不要使用Markdown符号（如#、*等）
    - 保持清晰的分段和缩进
    - 使用中文回答
    """

    user_prompt = f"""
    以下是{data[0]['city']}的空气质量数据（{len(data)}天）：
    {air_quality_data}

    请按以下要求分析：
    1. 用中文回答，分点列出关键结论
    2. 对PM2.5和AQI进行重点分析
    3. 给出可操作的改善建议
    4. 不要使用任何Markdown格式符号
    """

    response = client.chat.completions.create(
        model="deepseek-v3.1-250821",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7
    )

    clean_response = response.choices[0].message.content
    clean_response = clean_response.replace('#', '').replace('*', '')

    return {
        'response': clean_response
    }

