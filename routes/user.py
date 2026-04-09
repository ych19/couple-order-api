from fastapi import APIRouter, HTTPException, Query
from database import get_db_connection

router = APIRouter(prefix="/api/user", tags=["用户接口"])


@router.get("/list")
def get_user_list(
        page: int = Query(1, ge=1, description="页码，从1开始"),
        page_size: int = Query(10, ge=1, le=100, description="每页条数，最大100"),
        name: str = Query(None, description="按姓名模糊查询，可选")  # 新增：姓名查询参数
):
    """获取用户列表（分页 + 姓名模糊搜索）"""
    offset = (page - 1) * page_size
    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:
            # ======================
            # 1. 构建查询条件（支持姓名模糊搜索）
            # ======================
            params = []
            where_sql = ""

            if name:
                where_sql = " WHERE name LIKE %s"
                params.append(f"%{name}%")  # 模糊查询

            # ======================
            # 2. 查询总数（带条件）
            # ======================
            count_sql = f"SELECT COUNT(*) AS total FROM student {where_sql}"
            cursor.execute(count_sql, params)
            total = cursor.fetchone()['total']

            # ======================
            # 3. 查询分页数据（带条件）
            # ======================
            data_sql = f"SELECT * FROM student {where_sql} LIMIT %s OFFSET %s"
            cursor.execute(data_sql, params + [page_size, offset])
            data = cursor.fetchall()  # 字典游标直接返回

        return {
            "code": 200,
            "data": data,
            "msg": "success",
            "page": page,
            "page_size": page_size,
            "total": total
        }

    except Exception as e:
        print(f"查询错误：{str(e)}")
        raise HTTPException(status_code=500, detail="服务器查询失败，请稍后重试")

    finally:
        if conn:
            conn.close()

@router.get("/detail/{id}")
def get_user_detail(id: int):
    """获取用户详情"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM student WHERE id = %s"
            cursor.execute(sql, [id])
            data = cursor.fetchone()  # 字典游标直接返回
        if data:
            return {
                "code": 200,
                "data": data,
                "msg": "success"
            }
        else:
            raise HTTPException(status_code=404, detail="用户不存在")
    except Exception as e:
        print(f"查询错误：{str(e)}")
        raise HTTPException()

@router.post("/add")
def add_user(name: str, age: int, sex: int):
    """添加用户"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            sql = "INSERT INTO student (name, age, sex) VALUES (%s, %s, %s)"
            cursor.execute(sql, [name, age, sex])
            conn.commit()
        return {
            "code": 200,
            "msg": "添加成功"
        }
    except Exception as e:
        print(f"添加错误：{str(e)}")
        raise HTTPException(status_code=500, detail="添加失败，请稍后重试")
    finally:
        if conn:
            conn.close()


@router.post("/update")
def update_user(id: int, name: str, age: int, sex: int):
    """更新用户"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            sql = "UPDATE student SET name = %s, age = %s, sex = %s WHERE id = %s"
            cursor.execute(sql, [name, age, sex, id])
            conn.commit()
        return {
            "code": 200,
            "msg": "更新成功"
        }
    except Exception as e:
        print(f"更新错误：{str(e)}")
        raise HTTPException(status_code=500, detail="更新失败，请稍后重试")
    finally:
        if conn:
            conn.close()

@router.post("/delete")
def delete_user(id: int):
    """删除用户"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            sql = "DELETE FROM student WHERE id = %s"
            cursor.execute(sql, [id])
            conn.commit()
        return {
            "code": 200,
            "msg": "删除成功"
        }
    except Exception as e:
        print(f"删除错误：{str(e)}")
        raise HTTPException(status_code=500, detail="删除失败，请稍后重试")
    finally:
        if conn:
            conn.close()
