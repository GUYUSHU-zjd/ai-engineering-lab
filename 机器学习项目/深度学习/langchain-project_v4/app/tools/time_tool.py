# app/tools/time_tool.py
from langchain.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from app.services.time_service import time_service

class TimeCalculationInput(BaseModel):
    """时间计算输入参数"""
    operation: str = Field(..., description="时间操作类型: difference(时间差计算), timezone(时区时间), add(时间加法), calendar(日历信息), date_info(日期信息), current(当前时间)")
    start_time: str = Field(default="", description="开始时间，格式: YYYY-MM-DD HH:MM:SS")
    end_time: str = Field(default="", description="结束时间，格式: YYYY-MM-DD HH:MM:SS")
    timezone: str = Field(default="UTC", description="时区，例如: Asia/Shanghai, America/New_York")
    base_time: str = Field(default="", description="基础时间，用于时间加法，格式: YYYY-MM-DD HH:MM:SS")
    days: int = Field(default=0, description="天数，用于时间加法")
    hours: int = Field(default=0, description="小时数，用于时间加法")
    minutes: int = Field(default=0, description="分钟数，用于时间加法")
    seconds: int = Field(default=0, description="秒数，用于时间加法")
    year: int = Field(default=0, description="年份，用于日历查询")
    month: int = Field(default=0, description="月份，用于日历查询")
    date: str = Field(default="", description="日期，格式: YYYY-MM-DD，用于日期信息查询，如果为空则获取当前日期")

class TimeTool(BaseTool):
    name: str = "time_calculator"
    description: str = """
    进行时间和日期相关的计算，支持以下操作：
    1. 时间差计算(difference): 计算两个时间之间的时间差
    2. 时区时间(timezone): 获取特定时区的当前时间
    3. 时间加法(add): 在基础时间上增加指定的时间量
    4. 日历信息(calendar): 获取指定年月的日历信息
    5. 日期信息(date_info): 获取指定日期或当前日期的详细信息
    6. 当前时间(current): 获取当前时间
    
    使用示例：
    - 时间差计算: {"operation": "difference", "start_time": "2023-01-01 12:00:00", "end_time": "2023-01-02 14:30:00"}
    - 时区时间: {"operation": "timezone", "timezone": "Asia/Shanghai"}
    - 时间加法: {"operation": "add", "base_time": "2023-01-01 12:00:00", "days": 1, "hours": 2}
    - 日历信息: {"operation": "calendar", "year": 2023, "month": 4}
    - 日期信息: {"operation": "date_info", "date": "2023-04-06"} 或 {"operation": "date_info"} 获取当前日期信息
    - 当前时间: {"operation": "current"}
    """
    args_schema: Type[BaseModel] = TimeCalculationInput

    def _run(self, operation: str, start_time: str = "", end_time: str = "", 
             timezone: str = "UTC", base_time: str = "", days: int = 0, 
             hours: int = 0, minutes: int = 0, seconds: int = 0,
             year: int = 0, month: int = 0, date: str = "") -> str:
        """同步执行时间计算"""
        try:
            if operation == "difference":
                if not start_time or not end_time:
                    return "时间差计算需要提供开始时间和结束时间"
                result = time_service.calculate_time_difference(start_time, end_time)
            elif operation == "timezone":
                result = time_service.get_timezone_time(timezone)
            elif operation == "add":
                if not base_time:
                    return "时间加法需要提供基础时间"
                result = time_service.add_time(base_time, days, hours, minutes, seconds)
            elif operation == "calendar":
                if year <= 0 or month <= 0:
                    return "日历查询需要提供有效的年份和月份"
                result = time_service.get_calendar_info(year, month)
            elif operation == "date_info":
                # 如果date为空，则获取当前日期信息
                result = time_service.get_date_info(date if date else None)
            elif operation == "current":
                # 获取当前时间
                result = time_service.get_current_time()
            else:
                return f"不支持的操作类型: {operation}"
            
            if "error" in result:
                return result["error"]
            
            # 格式化结果
            return self._format_result(result, operation)
        except Exception as e:
            return f"时间计算时出错：{str(e)}"

    async def _arun(self, operation: str, start_time: str = "", end_time: str = "", 
                    timezone: str = "UTC", base_time: str = "", days: int = 0, 
                    hours: int = 0, minutes: int = 0, seconds: int = 0,
                    year: int = 0, month: int = 0, date: str = "") -> str:
        """异步执行时间计算"""
        # 由于时间计算是CPU密集型操作，直接调用同步版本
        return self._run(operation, start_time, end_time, timezone, base_time, 
                         days, hours, minutes, seconds, year, month, date)
    
    def _format_result(self, result: dict, operation: str) -> str:
        """格式化计算结果"""
        if operation == "difference":
            diff = result["difference"]
            return f"""
时间差计算结果:
开始时间: {result['start_time']}
结束时间: {result['end_time']}
时间差: {diff['days']}天 {diff['hours']}小时 {diff['minutes']}分钟 {diff['seconds']}秒
总计: {diff['total_seconds']}秒
            """.strip()
        
        elif operation == "timezone":
            return f"""
时区时间:
时区: {result['timezone']}
当前时间: {result['current_time']}
UTC偏移: {result['utc_offset']}
            """.strip()
        
        elif operation == "add":
            added = result["added"]
            return f"""
时间加法结果:
基础时间: {result['base_time']}
增加量: {added['days']}天 {added['hours']}小时 {added['minutes']}分钟 {added['seconds']}秒
结果时间: {result['result_time']}
            """.strip()
        
        elif operation == "calendar":
            calendar_str = f"日历信息:\n{result['year']}年{result['month']}月 ({result['month_name']})\n\n"
            calendar_str += " ".join(result['weekdays']) + "\n"
            
            for week in result['weeks']:
                week_str = ""
                for day in week:
                    if day == "":
                        week_str += "  . "
                    else:
                        week_str += f"{day:3d} "
                calendar_str += week_str + "\n"
            
            return calendar_str.strip()
        
        elif operation == "date_info":
            return f"""
日期信息:
日期: {result['date']}
年份: {result['year']}
月份: {result['month']}
日: {result['day']}
星期: {result['weekday_cn']} ({result['weekday_name']})
是否闰年: {'是' if result['is_leap_year'] else '否'}
本月天数: {result['days_in_month']}
本年第几天: {result['day_of_year']}
            """.strip()
        
        elif operation == "current":
            return f"""
当前时间:
时间: {result['current_time']}
时间戳: {result['timestamp']}
            """.strip()
        
        return str(result)

# 创建工具实例
time_tool = TimeTool()