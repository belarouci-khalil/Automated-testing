import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


def test_define_predefined_report(logged_in_page):
    page = logged_in_page
    driver = page.driver
    uid = str(int(time.time()))[-6:]

    page.open("pim/definePredefinedReport")
    page.set_input_by_label("Report Name", f"QA Predefined Report {uid}")

    # 1. Add 2 Selection Criteria
    for _ in range(2):
        page.select_dropdown_by_label("Selection Criteria", index=1)
        plus_btn = page.find_group_by_label("Selection Criteria").find_element(
            By.XPATH, "./following::button[.//i[contains(@class,'bi-plus')]][1]"
        )
        page.click_js(plus_btn)

    criteria_trash_btns = driver.find_elements(By.CSS_SELECTOR, "button i[class*='bi-trash']")
    assert len(criteria_trash_btns) >= 2, "Expected 2 selection criteria rows"

    # 2. Delete all criteria
    while True:
        trash_btns = driver.find_elements(By.CSS_SELECTOR, "button i[class*='bi-trash']")
        if not trash_btns:
            break
        page.click_js(trash_btns[0])

    # 3. Select "Current and Past Employees" in Include
    page.select_dropdown_by_label("Include", option_text="Current and Past Employees")

    # 4. Add at least 15 columns from 4 different groups
    groups_to_add = ["Personal", "Contact Details", "Job", "Salary"]
    for group_name in groups_to_add:
        page.select_dropdown_by_label("Select Display Field Group", option_text=group_name)
        for _col in range(4):
            page.select_dropdown_by_label("Select Display Field", index=1)
            add_field_btn = page.find_group_by_label("Select Display Field").find_element(
                By.XPATH, "./following::button[.//i[contains(@class,'bi-plus')]][1]"
            )
            page.click_js(add_field_btn)

    # 5. Check "Include Header" everywhere
    header_switches = driver.find_elements(
        By.XPATH, "//h6[normalize-space()='Display Fields']/following::span[contains(@class,'oxd-switch-input')]"
    )
    assert len(header_switches) == 4, f"Expected 4 display field groups, got {len(header_switches)}"
    for sw in header_switches:
        checkbox = sw.find_element(By.XPATH, "./preceding-sibling::input[@type='checkbox']")
        if not checkbox.is_selected():
            page.click_js(sw)

    # Verify at least 15 columns added before deletion
    chips = driver.find_elements(By.CSS_SELECTOR, ".oxd-chip")
    assert len(chips) >= 15, f"Expected at least 15 columns, found {len(chips)}"

    # 6. Delete any 3 columns
    for _ in range(3):
        chip_close = page.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".oxd-chip i.oxd-icon, .oxd-chip .bi-x"))
        )
        page.click_js(chip_close)

    # 7. Delete any 1 group
    group_trash = driver.find_elements(
        By.XPATH, "//h6[normalize-space()='Display Fields']/following::button[.//i[contains(@class,'bi-trash')]]"
    )
    assert len(group_trash) == 4
    page.click_js(group_trash[0])

    # 8. Verify at least 8-10 columns remain and save
    remaining_chips = driver.find_elements(By.CSS_SELECTOR, ".oxd-chip")
    assert len(remaining_chips) >= 8, f"Expected at least 8 columns remaining, found {len(remaining_chips)}"

    save_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    page.click_js(save_btn)
    page.wait_for_toast("Success")
    page.wait_for_loader()
