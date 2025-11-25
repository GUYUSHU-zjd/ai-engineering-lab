# app/test/test_time_tool.py
"""
时间工具和日历功能的专门测试文件
"""

import sys
import os
import asyncio
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.tools.time_tool import time_tool
from app.services.time_service import time_service

class TimeToolTest:
    """时间工具测试类"""
    
    def __init__(self):
        self.results = {"passed": 0, "failed": 0, "total": 0}
    
    def print_result(self, test_name, success, details=""):
        """打印测试结果"""
        self.results["total"] += 1
        if success:
            self.results["passed"] += 1
            status = "✅ 通过"
        else:
            self.results["failed"] += 1
            status = "❌ 失败"
        
        print(f"{status}: {test_name}")
        if details and not success:
            print(f"   详情: {details}")
    
    async def test_time_service_functions(self):
        """测试时间服务功能"""
        print("\n" + "="*60)
        print("⏱️  时间服务功能测试")
        print("="*60)
        
        # 测试时间差计算
        try:
            result = time_service.calculate_time_difference("2023-01-01 12:00:00", "2023-01-02 14:30:00")
            success = "error" not in result and "difference" in result
            self.print_result("时间差计算", success, str(result.get('error', '')) if not success else "")
        except Exception as e:
            self.print_result("时间差计算", False, f"异常: {str(e)}")
        
        # 测试时区时间获取
        try:
            result = time_service.get_timezone_time("Asia/Shanghai")
            success = "error" not in result and "current_time" in result
            self.print_result("时区时间获取", success, str(result.get('error', '')) if not success else "")
        except Exception as e:
            self.print_result("时区时间获取", False, f"异常: {str(e)}")
        
        # 测试时间加法
        try:
            result = time_service.add_time("2023-01-01 12:00:00", days=1, hours=2)
            success = "error" not in result and "result_time" in result
            self.print_result("时间加法", success, str(result.get('error', '')) if not success else "")
        except Exception as e:
            self.print_result("时间加法", False, f"异常: {str(e)}")
        
        # 测试日历信息获取
        try:
            result = time_service.get_calendar_info(2023, 4)
            success = "error" not in result and "weeks" in result
            self.print_result("日历信息获取", success, str(result.get('error', '')) if not success else "")
        except Exception as e:
            self.print_result("日历信息获取", False, f"异常: {str(e)}")
        
        # 测试指定日期信息获取
        try:
            result = time_service.get_date_info("2023-04-06")
            success = "error" not in result and "weekday_cn" in result
            self.print_result("指定日期信息获取", success, str(result.get('error', '')) if not success else "")
        except Exception as e:
            self.print_result("指定日期信息获取", False, f"异常: {str(e)}")
        
        # 测试当前日期信息获取（新增）
        try:
            result = time_service.get_date_info()  # 不传递参数，获取当前日期
            success = "error" not in result and "date" in result
            self.print_result("当前日期信息获取", success, str(result.get('error', '')) if not success else "")
        except Exception as e:
            self.print_result("当前日期信息获取", False, f"异常: {str(e)}")
    
    async def test_time_tool_functions(self):
        """测试时间工具功能"""
        print("\n" + "="*60)
        print("🧰 时间工具功能测试")
        print("="*60)
        
        # 测试时间差计算工具
        try:
            result = await time_tool._arun("difference", start_time="2023-01-01 12:00:00", end_time="2023-01-02 14:30:00")
            success = "时间差计算结果" in result
            self.print_result("时间差计算工具", success, result[:100] if not success else "")
        except Exception as e:
            self.print_result("时间差计算工具", False, f"异常: {str(e)}")
        
        # 测试时区时间获取工具
        try:
            result = await time_tool._arun("timezone", timezone="Asia/Shanghai")
            success = "时区时间" in result
            self.print_result("时区时间获取工具", success, result[:100] if not success else "")
        except Exception as e:
            self.print_result("时区时间获取工具", False, f"异常: {str(e)}")
        
        # 测试时间加法工具
        try:
            result = await time_tool._arun("add", base_time="2023-01-01 12:00:00", days=1, hours=2)
            success = "时间加法结果" in result
            self.print_result("时间加法工具", success, result[:100] if not success else "")
        except Exception as e:
            self.print_result("时间加法工具", False, f"异常: {str(e)}")
        
        # 测试日历信息获取工具
        try:
            result = await time_tool._arun("calendar", year=2023, month=4)
            success = "日历信息" in result and "2023年4月" in result
            self.print_result("日历信息获取工具", success, result[:100] if not success else "")
        except Exception as e:
            self.print_result("日历信息获取工具", False, f"异常: {str(e)}")
        
        # 测试指定日期信息获取工具
        try:
            result = await time_tool._arun("date_info", date="2023-04-06")
            success = "日期信息" in result and ("星期四" in result or "周四" in result)
            self.print_result("指定日期信息获取工具", success, result[:100] if not success else "")
        except Exception as e:
            self.print_result("指定日期信息获取工具", False, f"异常: {str(e)}")
        
        # 测试当前日期信息获取工具（新增）
        try:
            result = await time_tool._arun("date_info")  # 不传递date参数，获取当前日期
            success = "日期信息" in result and "日期" in result
            self.print_result("当前日期信息获取工具", success, result[:100] if not success else "")
            
            # 验证返回的日期是否为今天
            if success:
                # 从结果中提取日期
                import re
                date_match = re.search(r'日期: (\d{4}-\d{2}-\d{2})', result)
                if date_match:
                    returned_date = date_match.group(1)
                    today = datetime.now().strftime("%Y-%m-%d")
                    date_match_success = returned_date == today
                    self.print_result("当前日期信息准确性", date_match_success, 
                                    f"返回日期: {returned_date}, 实际日期: {today}" if not date_match_success else "")
                else:
                    self.print_result("当前日期信息准确性", False, "无法从结果中提取日期")
        except Exception as e:
            self.print_result("当前日期信息获取工具", False, f"异常: {str(e)}")
        
        # 测试错误处理
        try:
            result = await time_tool._arun("invalid_operation")
            success = "不支持的操作类型" in result
            self.print_result("错误处理", success, result[:100] if not success else "")
        except Exception as e:
            self.print_result("错误处理", False, f"异常: {str(e)}")
    
    def print_summary(self):
        """打印测试总结"""
        print("\n" + "="*60)
        print("📊 时间工具测试总结")
        print("="*60)
        print(f"总测试数: {self.results['total']}")
        print(f"通过测试: {self.results['passed']}")
        print(f"失败测试: {self.results['failed']}")
        print(f"通过率: {self.results['passed']/self.results['total']*100:.1f}%" if self.results['total'] > 0 else "通过率: 0%")
        
        if self.results['failed'] == 0:
            print("\n🎉 所有时间工具测试通过！")
        else:
            print(f"\n⚠️  有 {self.results['failed']} 个测试失败，请检查代码。")
    
    async def run_all_tests(self):
        """运行所有时间工具测试"""
        print("开始时间工具和日历功能测试")
        
        await self.test_time_service_functions()
        await self.test_time_tool_functions()
        
        self.print_summary()

if __name__ == "__main__":
    tester = TimeToolTest()
    asyncio.run(tester.run_all_tests())