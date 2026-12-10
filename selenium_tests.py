import os
import unittest
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

class FocusFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Set up Chrome options for headless mode in Docker/CI
        chrome_options = Options()
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")

        chromedriver_path = os.environ.get("CHROMEDRIVER_PATH", "/usr/bin/chromedriver")
        if os.path.exists(chromedriver_path):
            service = Service(executable_path=chromedriver_path)
        else:
            service = Service(ChromeDriverManager().install())

        # Initialize the driver
        cls.driver = webdriver.Chrome(service=service, options=chrome_options)
        cls.base_url = os.environ.get("BASE_URL", "http://localhost:8080").rstrip("/")
        cls.driver.implicitly_wait(10)
        cls.wait = WebDriverWait(cls.driver, 15)
        cls.test_email = f"test_{int(time.time())}@focusflow-test.com"
        cls.test_password = "password123"

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    # 1. Home Page Load
    def test_01_home_page_load(self):
        print("Running Test 1: Home Page Load")
        self.driver.get(self.base_url)
        hero_text = self.driver.find_element(By.TAG_NAME, "h1").text
        self.assertIn("Stay Organized", hero_text)

    # 2. Navigation to Login
    def test_02_nav_to_login(self):
        print("Running Test 2: Navigation to Login")
        self.driver.get(self.base_url)
        login_btn = self.driver.find_element(By.ID, "login-logout-button")
        login_btn.click()
        self.wait.until(EC.url_contains("/login"))
        self.assertTrue(self.driver.current_url.endswith("/login"))

    # 3. Navigation to Signup
    def test_03_nav_to_signup(self):
        print("Running Test 3: Navigation to Signup")
        self.driver.get(self.base_url)
        signup_link = self.driver.find_element(By.LINK_TEXT, "Sign Up Free")
        signup_link.click()
        self.wait.until(EC.url_contains("/signup"))
        self.assertTrue(self.driver.current_url.endswith("/signup"))

    # 4. Signup Validation - Invalid Password Length
    def test_04_signup_validation_password(self):
        print("Running Test 4: Signup Validation - Password Length")
        self.driver.get(f"{self.base_url}/signup")
        self.driver.find_element(By.ID, "full-name").send_keys("Test User")
        self.driver.find_element(By.ID, "dob").send_keys("01-01-2000")
        self.driver.find_element(By.ID, "signup-email").send_keys("short@test.com")
        self.driver.find_element(By.ID, "signup-password").send_keys("short")
        self.driver.find_element(By.ID, "confirm-password").send_keys("short")
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        self.wait.until(EC.alert_is_present())
        alert = self.driver.switch_to.alert
        alert_text = alert.text
        alert.accept()
        self.assertIn("8 characters", alert_text)

    # 5. Signup Validation - Password Mismatch
    def test_05_signup_validation_mismatch(self):
        print("Running Test 5: Signup Validation - Password Mismatch")
        self.driver.get(f"{self.base_url}/signup")
        self.driver.find_element(By.ID, "full-name").send_keys("Test User")
        self.driver.find_element(By.ID, "dob").send_keys("01-01-2000")
        self.driver.find_element(By.ID, "signup-email").send_keys("test@mismatch.com")
        self.driver.find_element(By.ID, "signup-password").send_keys("password123")
        self.driver.find_element(By.ID, "confirm-password").send_keys("password321")
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        self.wait.until(EC.alert_is_present())
        alert = self.driver.switch_to.alert
        alert_text = alert.text
        alert.accept()
        self.assertIn("not match", alert_text)

    # 6. Login with Invalid Credentials
    def test_06_login_invalid(self):
        print("Running Test 6: Login with Invalid Credentials")
        self.driver.get(f"{self.base_url}/login")
        self.driver.find_element(By.ID, "email").send_keys("invalid@example.com")
        self.driver.find_element(By.ID, "password").send_keys("wrongpass")
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        self.wait.until(EC.alert_is_present())
        alert = self.driver.switch_to.alert
        alert_text = alert.text.lower()
        alert.accept()
        self.assertTrue("invalid" in alert_text or "failed" in alert_text or "credentials" in alert_text)

    # 7. Successful Signup
    def test_07_signup_success(self):
        print("Running Test 7: Successful Signup")
        self.driver.get(f"{self.base_url}/signup")
        self.driver.find_element(By.ID, "full-name").send_keys("Selenium Tester")
        self.driver.find_element(By.ID, "dob").send_keys("2000-01-01")
        self.driver.find_element(By.ID, "signup-email").send_keys(self.test_email)
        self.driver.find_element(By.ID, "signup-password").send_keys(self.test_password)
        self.driver.find_element(By.ID, "confirm-password").send_keys(self.test_password)
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        self.wait.until(EC.alert_is_present())
        alert = self.driver.switch_to.alert
        alert_text = alert.text.lower()
        alert.accept()
        self.assertIn("successful", alert_text)
        self.wait.until(EC.url_contains("/login"))

    # 8. Successful Login
    def test_08_login_success(self):
        print("Running Test 8: Successful Login")
        self.driver.get(f"{self.base_url}/login")
        self.driver.find_element(By.ID, "email").send_keys(self.test_email)
        self.driver.find_element(By.ID, "password").send_keys(self.test_password)
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        self.wait.until(EC.alert_is_present())
        alert = self.driver.switch_to.alert
        alert_text = alert.text.lower()
        alert.accept()
        self.assertIn("successful", alert_text)
        self.wait.until(EC.url_contains("/dashboard"))

    # 9. Verify Dashboard Accessibility
    def test_09_dashboard_accessibility(self):
        print("Running Test 9: Dashboard Accessibility")
        self.driver.get(f"{self.base_url}/dashboard")
        self.assertIn("Dashboard", self.driver.page_source)
        self.wait.until(EC.text_to_be_present_in_element((By.TAG_NAME, "body"), "Selenium Tester"))

    # 10. Navigation to Study Planner
    def test_10_nav_study_planner(self):
        print("Running Test 10: Navigation to Study Planner")
        self.driver.get(f"{self.base_url}/dashboard")
        self.driver.find_element(By.LINK_TEXT, "Study Planner").click()
        self.wait.until(EC.url_contains("/study-planner"))
        self.assertIn("Study Planner", self.driver.page_source)

    # 11. Navigation to Tasks
    def test_11_nav_tasks(self):
        print("Running Test 11: Navigation to Tasks")
        self.driver.get(f"{self.base_url}/dashboard")
        self.driver.find_element(By.LINK_TEXT, "Tasks").click()
        self.wait.until(EC.url_contains("/tasks"))
        self.assertIn("Tasks", self.driver.page_source)

    # 12. Navigation to Notes
    def test_12_nav_notes(self):
        print("Running Test 12: Navigation to Notes")
        self.driver.get(f"{self.base_url}/dashboard")
        self.driver.find_element(By.LINK_TEXT, "Notes").click()
        self.wait.until(EC.url_contains("/notes"))
        self.assertIn("Notes", self.driver.page_source)

    # 13. Navigation to Feedback
    def test_13_nav_feedback(self):
        print("Running Test 13: Navigation to Feedback")
        self.driver.get(f"{self.base_url}/dashboard")
        self.driver.find_element(By.LINK_TEXT, "Feedback").click()
        self.wait.until(EC.url_contains("/feedback"))
        self.assertIn("Feedback", self.driver.page_source)

    # 14. Navigation to Pricing
    def test_14_nav_pricing(self):
        print("Running Test 14: Navigation to Pricing")
        self.driver.get(self.base_url)
        pricing_link = self.driver.find_element(By.LINK_TEXT, "Go Premium")
        pricing_link.click()
        self.wait.until(EC.url_contains("/pricing"))
        self.assertIn("Choose Your Plan", self.driver.page_source)

    # 15. Successful Logout
    def test_15_logout(self):
        print("Running Test 15: Successful Logout")
        self.driver.get(self.base_url)
        logout_btn = self.driver.find_element(By.ID, "login-logout-button")
        self.assertEqual(logout_btn.text, "Logout")
        logout_btn.click()
        
        self.wait.until(EC.alert_is_present())
        alert = self.driver.switch_to.alert
        alert_text = alert.text.lower()
        alert.accept()
        self.assertIn("logged out", alert_text)
        
        self.wait.until(EC.text_to_be_present_in_element((By.ID, "login-logout-button"), "Login"))
        login_btn = self.driver.find_element(By.ID, "login-logout-button")
        self.assertEqual(login_btn.text, "Login")

if __name__ == "__main__":
    unittest.main()
