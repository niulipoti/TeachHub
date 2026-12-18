"""认证服务启动入口。

用法：
  python run.py                       # 演示适配器（Mock）
  set AUTH_ADAPTER=school && python run.py   # 对接学校认证（Windows）
"""
import config
import store
from app import app


def main() -> None:
    store.init_db()
    schema = store.schema_snapshot()
    # 启动自检：数据库任何表都不得出现密码列
    forbidden = {"password", "passwd", "pwd", "password_hash"}
    for table, columns in schema.items():
        leaked = forbidden & set(c.lower() for c in columns)
        if leaked:
            raise RuntimeError(f"表 {table} 含禁止字段：{leaked}")
    print(f"[auth-service] adapter={config.AUTH_ADAPTER} db={config.DB_PATH}")
    print(f"[auth-service] listening http://{config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
