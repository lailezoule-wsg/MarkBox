from datetime import datetime, timezone, timedelta

# 定义东八区时区
CHINA_TZ = timezone(timedelta(hours=8))

def get_china_datetime():
    """获取东八区当前时间"""
    return datetime.now(CHINA_TZ)