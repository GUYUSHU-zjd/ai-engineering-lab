# app/services/time_service.py
"""
时间计算服务
提供各种时间计算功能，包括时区转换、时间差计算、日历功能等
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List
import pytz
import calendar

logger = logging.getLogger(__name__)

class TimeService:
    """时间计算服务"""
    
    def __init__(self):
        logger.info("时间服务初始化完成")
    
    def get_current_time(self) -> Dict:
        """
        获取当前时间信息
        
        Returns:
            包含当前时间信息的字典
        """
        try:
            now = datetime.now()
            return {
                "current_time": now.strftime("%Y-%m-%d %H:%M:%S"),
                "timestamp": now.timestamp()
            }
        except Exception as e:
            return {"error": f"获取当前时间时出错: {str(e)}"}
    
    def calculate_time_difference(self, start_time: str, end_time: str) -> Dict:
        """
        计算两个时间之间的时间差
        
        Args:
            start_time: 开始时间，格式为 "YYYY-MM-DD HH:MM:SS"
            end_time: 结束时间，格式为 "YYYY-MM-DD HH:MM:SS"
            
        Returns:
            包含时间差信息的字典
        """
        try:
            start_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
            end_dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
            
            # 计算时间差
            diff = end_dt - start_dt
            
            # 提取天数、小时数、分钟数和秒数
            days = diff.days
            hours, remainder = divmod(diff.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            
            return {
                "start_time": start_time,
                "end_time": end_time,
                "difference": {
                    "days": days,
                    "hours": hours,
                    "minutes": minutes,
                    "seconds": seconds,
                    "total_seconds": diff.total_seconds()
                }
            }
        except ValueError as e:
            return {"error": f"时间格式错误: {str(e)}"}
        except Exception as e:
            return {"error": f"计算时间差时出错: {str(e)}"}
    
    def get_timezone_time(self, timezone: str = "UTC") -> Dict:
        """
        获取特定时区的当前时间
        
        Args:
            timezone: 时区名称，例如 "Asia/Shanghai", "America/New_York"
            
        Returns:
            包含时区时间和信息的字典
        """
        try:
            tz = pytz.timezone(timezone)
            current_time = datetime.now(tz)
            
            return {
                "timezone": timezone,
                "current_time": current_time.strftime("%Y-%m-%d %H:%M:%S %Z"),
                "utc_offset": current_time.strftime("%z")
            }
        except pytz.exceptions.UnknownTimeZoneError:
            return {"error": f"未知的时区: {timezone}"}
        except Exception as e:
            return {"error": f"获取时区时间时出错: {str(e)}"}
    
    def add_time(self, base_time: str, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0) -> Dict:
        """
        在基础时间上增加指定的时间量
        
        Args:
            base_time: 基础时间，格式为 "YYYY-MM-DD HH:MM:SS"
            days: 天数
            hours: 小时数
            minutes: 分钟数
            seconds: 秒数
            
        Returns:
            计算后的时间信息
        """
        try:
            base_dt = datetime.strptime(base_time, "%Y-%m-%d %H:%M:%S")
            
            # 增加时间
            result_time = base_dt + timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
            
            return {
                "base_time": base_time,
                "added": {
                    "days": days,
                    "hours": hours,
                    "minutes": minutes,
                    "seconds": seconds
                },
                "result_time": result_time.strftime("%Y-%m-%d %H:%M:%S")
            }
        except ValueError as e:
            return {"error": f"时间格式错误: {str(e)}"}
        except Exception as e:
            return {"error": f"计算时间时出错: {str(e)}"}
    
    def get_calendar_info(self, year: int, month: int) -> Dict:
        """
        获取指定年月的日历信息
        
        Args:
            year: 年份
            month: 月份
            
        Returns:
            包含日历信息的字典
        """
        try:
            # 获取该月的日历
            cal = calendar.monthcalendar(year, month)
            
            # 获取月份名称
            month_name = calendar.month_name[month]
            
            # 构造日历数据
            calendar_data = {
                "year": year,
                "month": month,
                "month_name": month_name,
                "weeks": []
            }
            
            # 添加星期标题
            weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
            calendar_data["weekdays"] = weekdays
            
            # 添加每周的日期
            for week in cal:
                # 将0（表示月份外的日期）转换为空字符串
                formatted_week = [day if day != 0 else "" for day in week]
                calendar_data["weeks"].append(formatted_week)
            
            return calendar_data
        except Exception as e:
            return {"error": f"获取日历信息时出错: {str(e)}"}
    
    def get_date_info(self, date_str: str = None) -> Dict:
        """
        获取指定日期或当前日期的详细信息
        
        Args:
            date_str: 日期字符串，格式为 "YYYY-MM-DD"，如果为None则获取当前日期
            
        Returns:
            包含日期详细信息的字典
        """
        try:
            if date_str:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            else:
                # 获取当前日期
                date_obj = datetime.now()
            
            # 获取星期信息
            weekday_name = calendar.day_name[date_obj.weekday()]
            weekday_cn = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][date_obj.weekday()]
            
            # 获取是否为闰年
            is_leap = calendar.isleap(date_obj.year)
            
            # 获取该月的天数
            days_in_month = calendar.monthrange(date_obj.year, date_obj.month)[1]
            
            # 获取该年的第几天
            day_of_year = date_obj.timetuple().tm_yday
            
            return {
                "date": date_obj.strftime("%Y-%m-%d"),
                "year": date_obj.year,
                "month": date_obj.month,
                "day": date_obj.day,
                "weekday": date_obj.weekday() + 1,  # 1-7表示周一到周日
                "weekday_name": weekday_name,
                "weekday_cn": weekday_cn,
                "is_leap_year": is_leap,
                "days_in_month": days_in_month,
                "day_of_year": day_of_year
            }
        except ValueError as e:
            return {"error": f"日期格式错误: {str(e)}"}
        except Exception as e:
            return {"error": f"获取日期信息时出错: {str(e)}"}

# 创建服务实例
time_service = TimeService()