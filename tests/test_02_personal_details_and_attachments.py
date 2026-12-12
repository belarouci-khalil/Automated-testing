import os
import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


def _ensure_employee(page, shared_state):
    """Use employee from Test 1 if available, otherwise create one."""
    if "emp_number" in shared_state:
        return shared_state["emp_number"]

    uid = str(int(time.time()))[-6:]
    page.open("pim/addEmployee")
    page.wait.until(EC.visibility_of_element_located((By.NAME, "firstName"))).send_keys("PersEmp")
    page.driver.find_element(By.NAME, "lastName").send_keys(f"User{uid}")
    page.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    page.wait_for_toast("Success")
    page.wait.until(EC.url_contains("/pim/viewPersonalDetails/empNumber/"))
    page.wait_for_loader()
    match = re.search(r"empNumber/(\d+)", page.driver.current_url)
    assert match
    return match.group(1)


def test_personal_details_and_attachments(logged_in_page, test_assets, download_dir, shared_state):
    page = logged_in_page
    driver = page.driver
    emp_number = _ensure_employee(page, shared_state)

    # 1. Navigate to Personal Details
    page.open(f"pim/viewPersonalDetails/empNumber/{emp_number}")
    page.wait.until(EC.visibility_of_element_located((By.NAME, "firstName")))

    # Fill all fields in Personal Details form
    page.clear_and_type(driver.find_element(By.NAME, "middleName"), "UpdatedMid")
    page.set_input_by_label("Other Id", "OID-98765")
    page.set_input_by_label("Driver's License Number", "DL-2026-12345")
    page.set_input_by_label("License Expiry Date", "2028-10-05")
    page.select_dropdown_by_label("Nationality", index=2)
    page.select_dropdown_by_label("Marital Status", index=1)
    page.set_input_by_label("Date of Birth", "1995-10-05")

    # Select Gender radio
    male_radio = driver.find_element(By.XPATH, "//label[normalize-space()='Male']//span")
    page.click_js(male_radio)

    # Save Personal Details
    personal_save = driver.find_elements(By.CSS_SELECTOR, "button[type='submit']")[0]
    page.click_js(personal_save)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    # Fill Custom Fields if present
    custom_labels = [el.text.strip() for el in driver.find_elements(By.CSS_SELECTOR, "label.oxd-label")]
    if "Blood Type" in custom_labels:
        page.select_dropdown_by_label("Blood Type", index=1)
        if "Test_Field" in custom_labels:
            page.set_input_by_label("Test_Field", "QA Test Value")
        submit_buttons = driver.find_elements(By.CSS_SELECTOR, "button[type='submit']")
        if len(submit_buttons) > 1:
            page.click_js(submit_buttons[1])
            page.wait_for_toast("Success")
            page.wait_for_loader()

    # 2. Attach 2 files
    for idx, (file_key, comment) in enumerate(
        [("file1", "First attachment note"), ("file2", "Second attachment note")], start=1
    ):
        add_btn = page.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//h6[normalize-space()='Attachments']/following::button[contains(.,'Add')][1]")
            )
        )
        page.click_js(add_btn)
        file_input = page.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
        file_input.send_keys(test_assets[file_key])

        comment_box = page.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "textarea[placeholder='Type comment here']"))
        )
        page.clear_and_type(comment_box, comment)

        save_att = driver.find_elements(By.CSS_SELECTOR, "button[type='submit']")[-1]
        page.click_js(save_att)
        page.wait_for_toast("Success")
        page.wait_for_loader()

    rows = page.wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".orangehrm-attachment .oxd-table-body .oxd-table-row"))
    )
    assert len(rows) >= 2, f"Expected at least 2 attachments, found {len(rows)}"

    # 3. Test Editing an attachment
    edit_btn = rows[0].find_element(By.CSS_SELECTOR, "button i.bi-pencil-fill")
    page.click_js(edit_btn)
    comment_box = page.wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "textarea[placeholder='Type comment here']"))
    )
    edited_comment = "Edited attachment note"
    page.clear_and_type(comment_box, edited_comment)
    save_att = driver.find_elements(By.CSS_SELECTOR, "button[type='submit']")[-1]
    page.click_js(save_att)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    updated_table_text = driver.find_element(By.CSS_SELECTOR, ".orangehrm-attachment .oxd-table-body").text
    assert edited_comment in updated_table_text

    # 4. Test Downloading an attachment
    before_files = set(os.listdir(download_dir))
    rows = driver.find_elements(By.CSS_SELECTOR, ".orangehrm-attachment .oxd-table-body .oxd-table-row")
    download_btn = rows[0].find_element(By.CSS_SELECTOR, "button i.bi-download")
    page.click_js(download_btn)

    downloaded_file = None
    deadline = time.time() + 15
    while time.time() < deadline:
        current_files = set(os.listdir(download_dir))
        new_files = [f for f in (current_files - before_files) if not f.endswith(".crdownload")]
        if new_files:
            downloaded_file = os.path.join(download_dir, new_files[0])
            break
        time.sleep(0.3)

    assert downloaded_file and os.path.getsize(downloaded_file) > 0, "Attachment file was not downloaded"

    # 5. Test Deleting an attachment
    count_before = len(rows)
    delete_btn = rows[0].find_element(By.CSS_SELECTOR, "button i.bi-trash")
    page.click_js(delete_btn)
    confirm_delete = page.wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".oxd-dialog-container-default button.oxd-button--label-danger"))
    )
    page.click_js(confirm_delete)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    rows_after = driver.find_elements(By.CSS_SELECTOR, ".orangehrm-attachment .oxd-table-body .oxd-table-row")
    assert len(rows_after) == count_before - 1
