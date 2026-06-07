import joblib
import numpy as np


def predict(pm25, so2, no2, pm10, co, season):
    try:
        # 加载模型和标签编码器
        model = joblib.load("build_model/best_model.pkl")
        le = joblib.load("build_model/label_encoder.pkl")  # 用于编码季节变量

        # 将季节变量转换为数值（使用之前保存的LabelEncoder）
        season_encoded = le.transform([season])[0]  # [0] 因为 transform 返回的是数组

        # 构造输入特征数组（确保顺序与模型训练时一致）
        features = np.array([[pm25, so2, no2, pm10, co, season_encoded]])

        # 进行预测
        pred = model.predict(features)

        # 返回四舍五入后的结果
        return round(pred[0], 0)
    except Exception as e:
        raise ValueError(f"预测失败: {str(e)}")
