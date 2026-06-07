import pymysql
from config import Config


def coon():
    con = pymysql.connect(host=Config.DB_HOST, port=Config.DB_PORT, user=Config.DB_USER, password=Config.DB_PASSWORD,
                          db=Config.DB_NAME,
                          )  # 连接数据库
    cur = con.cursor()
    return con, cur


def close():
    con, cur = coon()  # 关闭数据库
    cur.close()
    con.close()


def query(sql):
    con, cur = coon()  # 查询数据库
    cur.execute(sql)
    res = cur.fetchall()
    close()
    return res


def insert(sql):
    con, cur = coon()  # 删除、修改数据库表
    cur.execute(sql)
    con.commit()
    close()
