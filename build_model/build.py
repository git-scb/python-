import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib  # 用于保存和加载模型


def getData():
    # 读取数据
    df = pd.read_csv("data.csv",
                     names=['city', 'date', 'aqiQuality', 'AQI', 'rank', 'PM2.5', 'PM10', 'So2', 'No2', 'Co', 'O3'])

    # 添加季节特征
    df['date'] = pd.to_datetime(df['date'])  # 转换为 datetime 类型
    df['month'] = df['date'].dt.month  # 提取月份

    # 定义季节映射
    def get_season(month):
        if month in [3, 4, 5]:
            return 'spring'
        elif month in [6, 7, 8]:
            return 'summer'
        elif month in [9, 10, 11]:
            return 'autumn'
        else:
            return 'winter'

    df['season'] = df['month'].apply(get_season)  # 添加季节列

    # 选择相关的特征列（移除了O3）
    features = ["PM2.5", "So2", "No2", "PM10", "Co", "season"]
    products = df[["AQI"] + features]  # 目标变量 + 特征

    # 确保数据的类型正确
    products['PM2.5'] = products['PM2.5'].astype('int')
    products['So2'] = products['So2'].astype('int')
    products['No2'] = products['No2'].astype('int')
    products['PM10'] = products['PM10'].astype('int')
    products['Co'] = products['Co'].astype('float')
    products['AQI'] = products['AQI'].astype('int')

    # 对季节进行 Label Encoding
    le = LabelEncoder()
    products['season_encoded'] = le.fit_transform(products['season'])

    print(products.head())
    return products, le  # 返回数据 + LabelEncoder 对象（用于后续预测）


def model_train(data, le=None):
    # 划分训练集和测试集（移除了O3）
    features = ["PM2.5", "So2", "No2", "PM10", "Co", "season_encoded"]
    x = data[features]
    y = data['AQI']

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.25, random_state=1
    )

    # 初始化模型
    linear_model = LinearRegression()
    rf_model = RandomForestRegressor(random_state=1)
    knn_model = KNeighborsRegressor()

    # 训练模型
    linear_model.fit(x_train, y_train)
    rf_model.fit(x_train, y_train)
    knn_model.fit(x_train, y_train)

    # 预测
    linear_pred = linear_model.predict(x_test)
    rf_pred = rf_model.predict(x_test)
    knn_pred = knn_model.predict(x_test)

    # 计算均方误差（MSE）和其他评估指标
    linear_mse = mean_squared_error(y_test, linear_pred)
    rf_mse = mean_squared_error(y_test, rf_pred)
    knn_mse = mean_squared_error(y_test, knn_pred)

    linear_mae = mean_absolute_error(y_test, linear_pred)
    rf_mae = mean_absolute_error(y_test, rf_pred)
    knn_mae = mean_absolute_error(y_test, knn_pred)

    linear_r2 = r2_score(y_test, linear_pred)
    rf_r2 = r2_score(y_test, rf_pred)
    knn_r2 = r2_score(y_test, knn_pred)

    # 打印模型性能
    print(f"Linear Regression MSE: {linear_mse}, MAE: {linear_mae}, R²: {linear_r2}")
    print(f"Random Forest MSE: {rf_mse}, MAE: {rf_mae}, R²: {rf_r2}")
    print(f"KNN MSE: {knn_mse}, MAE: {knn_mae}, R²: {knn_r2}")

    # 选择最优模型
    models = {
        "Linear Regression": linear_model,
        "Random Forest": rf_model,
        "KNN": knn_model
    }
    best_model_name = min(models.keys(), key=lambda x: mean_squared_error(y_test, models[x].predict(x_test)))
    best_model = models[best_model_name]

    print(f"Best model: {best_model_name}")

    # 保存最佳模型和 LabelEncoder
    joblib.dump(best_model, "best_model.pkl")
    joblib.dump(le, "label_encoder.pkl")  # 保存季节编码器

    return best_model, le


def model_tune_rf(data, le=None):
    # 使用GridSearchCV对RandomForest模型进行超参数调优（移除了O3）
    features = ["PM2.5", "So2", "No2", "PM10", "Co", "season_encoded"]
    x = data[features]
    y = data['AQI']

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.25, random_state=1
    )

    rf_model = RandomForestRegressor(random_state=1)

    # 设置参数范围
    param_grid = {
        'n_estimators': [100, 200, 300],
        'max_depth': [None, 10, 20, 30],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4]
    }

    grid_search = GridSearchCV(estimator=rf_model, param_grid=param_grid, cv=5, n_jobs=-1, verbose=2)
    grid_search.fit(x_train, y_train)

    print("Best parameters found: ", grid_search.best_params_)

    # 使用调优后的模型进行预测
    best_rf_model = grid_search.best_estimator_

    # 预测
    rf_pred = best_rf_model.predict(x_test)

    # 计算均方误差（MSE）和其他评估指标
    rf_mse = mean_squared_error(y_test, rf_pred)
    rf_mae = mean_absolute_error(y_test, rf_pred)
    rf_r2 = r2_score(y_test, rf_pred)

    print(f"Random Forest (Tuned) MSE: {rf_mse}, MAE: {rf_mae}, R²: {rf_r2}")

    # 保存最佳模型和 LabelEncoder
    joblib.dump(best_rf_model, "best_rf_model_tuned.pkl")
    joblib.dump(le, "label_encoder.pkl")  # 保存季节编码器

    return best_rf_model, le


def pred(model, le, *args):
    # 最后一个参数是季节（字符串），需要先编码
    season = args[-1]
    other_features = list(args[:-1])

    # 对季节进行编码
    season_encoded = le.transform([season])[0]

    # 组合所有特征（移除了O3）
    features = other_features + [season_encoded]

    # 进行预测
    pred = model.predict([features])
    print(f"Prediction: {round(pred[0], 0)}")
    return round(pred[0], 0)


def load_model():
    # 加载已保存的模型和 LabelEncoder
    model = joblib.load("best_model.pkl")
    le = joblib.load("label_encoder.pkl")
    return model, le


if __name__ == '__main__':
    trainData, le = getData()

    # 训练并保存最佳模型
    model, le = model_train(trainData, le)

    # 使用训练好的模型进行预测（示例：PM2.5=10, So2=2, No2=18, PM10=40, Co=0.75, season='winter'）
    print(pred(model, le, 10, 2, 18, 40, 0.75, 'winter'))

    # 调优RandomForest模型
    best_rf_model, le = model_tune_rf(trainData, le)

    # 使用调优后的模型进行预测
    print(pred(best_rf_model, le, 10, 2, 18, 40, 0.75, 'winter'))

    # 加载保存的模型并进行预测
    loaded_model, loaded_le = load_model()
    print(pred(loaded_model, loaded_le, 10, 2, 18, 40, 0.75, 'winter'))