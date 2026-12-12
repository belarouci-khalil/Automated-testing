import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


def test_add_employee_job_supervisor_and_search(logged_in_page, test_assets, shared_state):
    page = logged_in_page
    driver = page.driver
    uid = str(int(time.time()))[-6:]

    first_name = "TestEmp"
    middle_name = "Auto"
    last_name = f"User{uid}"
    username = f"testuser_{uid}"

    # 1. Navigate to Add Employee
    page.open("pim/addEmployee")

    # Upload employee profile image
    file_input = page.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
    file_input.send_keys(test_assets["image"])

    # Fill employee full name
    page.wait.until(EC.visibility_of_element_located((By.NAME, "firstName"))).send_keys(first_name)
    driver.find_element(By.NAME, "middleName").send_keys(middle_name)
    driver.find_element(By.NAME, "lastName").send_keys(last_name)

    # Enable "Create Login Details" toggle
    login_toggle = page.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".oxd-switch-input")))
    page.click_js(login_toggle)

    # Fill login details
    page.set_input_by_label("Username", username)
    page.set_input_by_label("Password", "TestPass123!")
    page.set_input_by_label("Confirm Password", "TestPass123!")

    # Save employee
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    page.wait_for_toast("Success")
    page.wait.until(EC.url_contains("/pim/viewPersonalDetails/empNumber/"))
    page.wait_for_loader()

    match = re.search(r"empNumber/(\d+)", driver.current_url)
    assert match, f"Could not extract empNumber from URL: {driver.current_url}"
    emp_number = match.group(1)

    shared_state["emp_number"] = emp_number
    shared_state["first_name"] = first_name
    shared_state["middle_name"] = middle_name
    shared_state["last_name"] = last_name

    # 2. Go to Job section
    page.open(f"pim/viewJobDetails/empNumber/{emp_number}")
    page.set_input_by_label("Joined Date", "2024-10-05")
    page.select_dropdown_by_label("Job Title", index=1)
    page.select_dropdown_by_label("Job Category", index=1)
    page.select_dropdown_by_label("Location", index=1)
    page.select_dropdown_by_label("Employment Status", option_text="Full-Time Permanent")

    save_btn = page.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
    page.click_js(save_btn)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    # 3. Go to Report-to section and add supervisor Odis Adalwin
    page.open(f"pim/viewReportToDetails/empNumber/{emp_number}")
    add_supervisor_btn = page.wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//h6[normalize-space()='Assigned Supervisors']/following::button[contains(.,'Add')][1]")
        )
    )
    page.click_js(add_supervisor_btn)

    page.select_autocomplete_by_label("Name", "Odis Adalwin", exact_match="Odis Adalwin")
    page.select_dropdown_by_label("Reporting Method", index=1)

    sup_save = page.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
    page.scroll_into_view(sup_save)
    sup_save.click()
    page.wait_for_toast("Success")
    page.wait_for_loader()

    # 4. Search in Employee List
    page.open("pim/viewEmployeeList")
    page.select_dropdown_by_label("Employment Status", option_text="Full-Time Permanent")
    page.select_autocomplete_by_label("Supervisor Name", "Odis Adalwin", exact_match="Odis Adalwin")

    search_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    page.click_js(search_btn)
    page.wait_for_loader()

    # Verify the created employee appears in the results table
    table_xpath = f"//div[contains(@class,'oxd-table-body')]//div[contains(@class,'oxd-table-row')][contains(.,'{last_name}')]"
    found_row = page.wait.until(EC.visibility_of_element_located((By.XPATH, table_xpath)))
    assert first_name in found_row.text and last_name in found_row.text
