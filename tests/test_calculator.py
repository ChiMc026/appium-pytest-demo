"""用例层：只写测试步骤和断言，不碰定位表达式。"""
import pytest
from pages.calculator_page import CalculatorPage


@pytest.mark.parametrize("a, b, expected", [
    (8, 5, "13"),
    (0, 0, "0"),
    (99, 1, "100"),
])
def test_add(driver, a, b, expected):
    """a + b = expected。三组数据会各跑一次，报告里算三条用例。"""
    page = CalculatorPage(driver)
    page.clean_screen()

    page.input_number(a)
    page.tap_plus()
    page.input_number(b)
    page.tap_equal()

    assert page.wait_result(expected) == expected
