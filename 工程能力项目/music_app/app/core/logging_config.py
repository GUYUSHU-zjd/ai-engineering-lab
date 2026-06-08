import logging
import logging.config
import os
from pythonjsonlogger import jsonlogger
from datetime import datetime
from typing import Dict, Any

from app.core.config import settings


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """自定义JSON日志格式化器"""
    
    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]) -> None:
        super().add_fields(log_record, record, message_dict)
        
        # 添加时间戳
        if not log_record.get('timestamp'):
            log_record['timestamp'] = datetime.utcnow().isoformat() + 'Z'
        
        # 添加日志级别
        if log_record.get('level'):
            log_record['level'] = log_record['level'].upper()
        else:
            log_record['level'] = record.levelname
            
        # 添加应用信息
        log_record['app_name'] = settings.APP_NAME
        log_record['app_version'] = settings.APP_VERSION
        log_record['environment'] = settings.ENVIRONMENT


def setup_logging() -> None:
    """设置日志配置"""
    
    # 确保日志目录存在
    log_dir = os.path.dirname(settings.LOG_FILE)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    # 日志配置字典
    log_config = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'standard': {
                'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
            },
            'json': {
                '()': CustomJsonFormatter,
                'format': '%(timestamp)s %(level)s %(name)s %(message)s'
            }
        },
        'handlers': {
            'console': {
                'level': settings.LOG_LEVEL,
                'class': 'logging.StreamHandler',
                'formatter': 'standard' if settings.LOG_FORMAT == 'standard' else 'json'
            },
            'file': {
                'level': settings.LOG_LEVEL,
                'class': 'logging.handlers.RotatingFileHandler',
                'filename': settings.LOG_FILE,
                'maxBytes': 10 * 1024 * 1024,  # 10MB
                'backupCount': 5,
                'formatter': 'json',
                'encoding': 'utf-8'
            }
        },
        'loggers': {
            '': {  # 根日志记录器
                'handlers': ['console', 'file'],
                'level': settings.LOG_LEVEL,
                'propagate': False
            },
            'app': {
                'handlers': ['console', 'file'],
                'level': settings.LOG_LEVEL,
                'propagate': False
            },
            'uvicorn': {
                'handlers': ['console', 'file'],
                'level': 'INFO',
                'propagate': False
            },
            'uvicorn.error': {
                'handlers': ['console', 'file'],
                'level': 'INFO',
                'propagate': False
            },
            'uvicorn.access': {
                'handlers': ['console', 'file'],
                'level': 'INFO',
                'propagate': False
            }
        }
    }
    
    # 应用日志配置
    logging.config.dictConfig(log_config)


def get_logger(name: str) -> logging.Logger:
    """
    获取指定名称的日志记录器
    
    Args:
        name: 日志记录器名称
        
    Returns:
        logging.Logger: 日志记录器实例
    """
    return logging.getLogger(name)


# 初始化日志配置
setup_logging()

# 导出常用的日志记录器
logger = get_logger('app')