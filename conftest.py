"""pytest 的全局夹具：负责 driver 的创建和销毁。

fixture 的作用：每个用例开始前自动执行 yield 之前的代码，
用例结束后自动执行 yield 之后的代码。用例本身只管测试逻辑。
"""
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options

APPIUM_SERVER = "http://127.0.0.1:4723"


def create_driver():
    """填参数表 + 拨号，这部分和单文件脚本里一模一样。"""
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.udid = "127.0.0.1:21503"
    options.app_package = "com.ibox.calculators"
    options.app_activity = ".SplashActivity"
    options.app_wait_activity = "com.ibox.calculators.CalculatorActivity"
    options.no_reset = True
    return webdriver.Remote(APPIUM_SERVER, options=options)


@pytest.fixture(scope="session")
def driver():
    """session 级夹具：各条用例共用一个 driver，跑完就 quit。"""
    d = create_driver()
    yield d          # 把 driver 交给用例
    d.quit()         # 用例结束后断开连接
