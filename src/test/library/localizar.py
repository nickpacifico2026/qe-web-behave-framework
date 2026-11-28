"""Ayudas para declarar locators en pages/Objects."""
from selenium.webdriver.common.by import By


def testid(valor):
    """Locator por identificador de automatización: [data-testid='valor'] o, si no, #valor."""
    return (By.CSS_SELECTOR, f"[data-testid='{valor}'], #{valor}")
