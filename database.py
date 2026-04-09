import pymysql
from config import DB_CONFIG

# 数据库连接池/单例连接
def get_db_connection():
    """获取数据库连接"""
    return pymysql.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        charset=DB_CONFIG["charset"],
        cursorclass=pymysql.cursors.DictCursor  # 直接返回字典格式，方便转JSON
    )

# 测试连接
if __name__ == "__main__":
    conn = get_db_connection()
    print("数据库连接成功！")
    conn.close()