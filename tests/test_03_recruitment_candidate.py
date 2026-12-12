import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


def test_add_candidate_shortlist_and_schedule_interview(logged_in_page, test_assets):
    page = logged_in_page
    driver = page.driver
    uid = str(int(time.time()))[-6:]

    first_name = "Cand"
    middle_name = "Auto"
    last_name = f"Test{uid}"

    # 1. Add Candidate
    page.open("recruitment/addCandidate")
    page.wait.until(EC.visibility_of_element_located((By.NAME, "firstName"))).send_keys(first_name)
    driver.find_element(By.NAME, "middleName").send_keys(middle_name)
    driver.find_element(By.NAME, "lastName").send_keys(last_name)

    page.select_dropdown_by_label("Vacancy", index=1)
    page.set_input_by_label("Email", f"cand_{uid}@example.com")
    page.set_input_by_label("Contact Number", "+15550102030")

    # Attach resume file
    file_input = driver.find_element(By.CSS_SELECTOR, "input[type='file']")
    file_input.send_keys(test_assets["resume"])

    page.set_input_by_label("Keywords", "Selenium, Python, Automation")
    page.set_input_by_label("Date of Application", "2025-10-05")
    page.set_input_by_label("Notes", "Automated candidate profile created by Selenium.")

    consent_cb = driver.find_element(By.CSS_SELECTOR, ".oxd-checkbox-input")
    page.click_js(consent_cb)

    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    page.wait_for_toast("Success")
    page.wait_for_loader()

    # 2. Shortlist Candidate
    shortlist_btn = page.wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Shortlist']"))
    )
    page.click_js(shortlist_btn)
    page.wait_for_loader()

    page.set_input_by_label("Notes", "Shortlisted via automated Selenium test.")
    save_btn = page.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
    page.click_js(save_btn)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    # 3. Schedule Interview
    schedule_btn = page.wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Schedule Interview']"))
    )
    page.click_js(schedule_btn)
    page.wait_for_loader()

    page.set_input_by_label("Interview Title", f"QA Technical Interview {uid}")
    page.select_autocomplete_by_label("Interviewer", "a")
    page.set_input_by_label("Date", "2026-10-05")
    page.set_input_by_label("Time", "10:00 AM")
    page.set_input_by_label("Notes", "Interview scheduled via Selenium WebDriver.")

    save_interview = page.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
    page.click_js(save_interview)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    status_text = page.wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".orangehrm-recruitment-status"))
    ).text
    assert "Interview Scheduled" in status_text
