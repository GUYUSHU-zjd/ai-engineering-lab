import logging
import functools
import time
from typing import Any, Callable
from .logging_config import logger
from .config import settings

class SmartLogger:
    """智能日志记录器，可根据配置和上下文智能记录日志"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
    def info(self, message: str, detailed: bool = False):
        """记录INFO级别日志"""
        if detailed and not settings.ENABLE_DETAILED_LOGGING:
            return
        self.logger.info(message)
        
    def debug(self, message: str, detailed: bool = False):
        """记录DEBUG级别日志"""
        if detailed and not settings.ENABLE_DETAILED_LOGGING:
            return
        self.logger.debug(message)
        
    def warning(self, message: str):
        """记录WARNING级别日志"""
        self.logger.warning(message)
        
    def error(self, message: str):
        """记录ERROR级别日志"""
        self.logger.error(message)
        
    def log_execution_time(self, func: Callable) -> Callable:
        """装饰器：记录函数执行时间"""
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                execution_time = time.time() - start_time
                self.logger.info(f"{func.__name__} 执行完成，耗时: {execution_time:.2f}秒")
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                self.logger.error(f"{func.__name__} 执行失败，耗时: {execution_time:.2f}秒，错误: {str(e)}")
                raise
                
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                self.logger.info(f"{func.__name__} 执行完成，耗时: {execution_time:.2f}秒")
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                self.logger.error(f"{func.__name__} 执行失败，耗时: {execution_time:.2f}秒，错误: {str(e)}")
                raise
                
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper

    def log_tool_usage(self, tool_name: str, input_data: Any, output_data: Any = None, error: str = None):
        """记录工具使用情况"""
        if error:
            self.logger.error(f"工具 {tool_name} 执行失败: {error}")
        elif settings.ENABLE_DETAILED_LOGGING:
            self.logger.info(f"工具 {tool_name} 执行成功 - 输入: {str(input_data)[:200]}{'...' if len(str(input_data)) > 200 else ''}")
            if output_data:
                self.logger.debug(f"工具 {tool_name} 输出: {str(output_data)[:500]}{'...' if len(str(output_data)) > 500 else ''}")

# 创建全局智能日志记录器实例
smart_logger = SmartLogger("weather_agent")

# 兼容旧的日志记录方式
def get_logger(name: str = "weather_agent") -> SmartLogger:
    """获取智能日志记录器"""
    return SmartLogger(name)