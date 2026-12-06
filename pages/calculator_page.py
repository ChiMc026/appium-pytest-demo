"""页面对象层：封装计算器的元素定位和页面操作。

Page Object 模式：用例只调方法，不碰定位表达式。
元素变了只改这里，用例不用动。
"""
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

PKG = "com.ibox.calculators"


class CalculatorPage:
    # 结果框没有 resource-id，只能用父容器 cv 下的第 2 个 TextView
    RESULT = (AppiumBy.XPATH,
              f"//android.widget.RelativeLayout[@resource-id='{PKG}:id/cv']"
              "/android.widget.TextView[2]")

    def __init__(self, driver):
        self.driver = driver

    def _click(self, locator):
        """所有点击都先等按钮可点，等待逻辑只写这一份。"""
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(locator)
        ).click()

    def tap_digit(self, digit):
        """按数字键，digit 是 0~9 的整数。"""
        self._click((AppiumBy.ID, f"{PKG}:id/digit{digit}"))

    def input_number(self, number):
        """输入一个多位数，99 就是按两次 9。"""
        for ch in str(number):
            self.tap_digit(int(ch))

    def tap_plus(self):
        self._click((AppiumBy.ID, f"{PKG}:id/plus"))

    def tap_equal(self):
        self._click((AppiumBy.ID, f"{PKG}:id/equal"))

    def get_result(self):
        """读结果框的文字。"""
        return self.driver.find_element(*self.RESULT).text

    def wait_result(self, expected):
        """等到结果框变成期望值，再把它读出来。"""
        WebDriverWait(self.driver, 5).until(
            lambda d: self.get_result() == expected
        )
        return self.get_result()

    def clean_screen(self):
        """清屏"""
        self._click((AppiumBy.ID, f"{PKG}:id/clear"))