import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC


def _find_post_by_text(page, text):
    xpath = f"//div[contains(@class,'orangehrm-buzz') and contains(@class,'oxd-sheet')][contains(.,\"{text}\")]"
    return page.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))


def test_buzz_post_like_edit_comment_and_delete(logged_in_page, test_assets):
    page = logged_in_page
    driver = page.driver
    uid = str(int(time.time()))[-6:]

    initial_msg = f"Selenium Buzz Photo Post {uid}"
    edited_msg = f"Selenium Buzz Edited Post {uid}"
    initial_comment = f"Initial comment {uid}"
    edited_comment = f"Edited comment {uid}"

    # 1. Open Buzz and Share Photo + Message
    page.open("buzz/viewBuzz")
    share_photos_btn = page.wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Share Photos')]"))
    )
    page.click_js(share_photos_btn)

    modal = page.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".oxd-dialog-container-default")))
    textarea = modal.find_element(By.CSS_SELECTOR, "textarea")
    textarea.send_keys(initial_msg)

    file_input = modal.find_element(By.CSS_SELECTOR, "input[type='file']")
    file_input.send_keys(test_assets["image"])

    share_submit = modal.find_element(By.CSS_SELECTOR, "button[type='submit']")
    page.click_js(share_submit)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    # 2. Like the post
    post = _find_post_by_text(page, initial_msg)
    like_btn = post.find_element(By.CSS_SELECTOR, ".orangehrm-buzz-post-actions svg#heart-svg, .orangehrm-buzz-post-actions #heart")
    page.scroll_into_view(like_btn)
    like_btn.click()
    page.wait.until(lambda d: "1 Like" in _find_post_by_text(page, initial_msg).text)

    # 3. Edit the post
    post = _find_post_by_text(page, initial_msg)
    menu_btn = post.find_element(By.CSS_SELECTOR, "button i.bi-three-dots")
    page.click_js(menu_btn)

    edit_post_opt = page.wait.until(
        EC.element_to_be_clickable((By.XPATH, "//li[contains(@class,'orangehrm-buzz-post-header-config-item')][contains(.,'Edit Post')]"))
    )
    page.click_js(edit_post_opt)

    modal = page.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".oxd-dialog-container-default")))
    edit_textarea = modal.find_element(By.CSS_SELECTOR, "textarea")
    page.clear_and_type(edit_textarea, edited_msg)
    modal_save = modal.find_element(By.CSS_SELECTOR, "button[type='submit']")
    page.click_js(modal_save)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    post = _find_post_by_text(page, edited_msg)

    # 4. Write a comment on the post
    comment_icon = post.find_element(By.CSS_SELECTOR, "button i.bi-chat-text-fill")
    page.click_js(comment_icon)

    comment_input = post.find_element(By.CSS_SELECTOR, "input[placeholder='Write your comment...']")
    page.scroll_into_view(comment_input)
    comment_input.send_keys(initial_comment)
    comment_input.send_keys(Keys.ENTER)
    page.wait.until(lambda d: initial_comment in _find_post_by_text(page, edited_msg).text)

    # 5. Like the comment
    post = _find_post_by_text(page, edited_msg)
    comment_like = post.find_element(
        By.XPATH,
        f".//div[contains(@class,'orangehrm-comment-wrapper')][contains(.,\"{initial_comment}\")]//p[normalize-space()='Like']",
    )
    page.click_js(comment_like)
    page.wait.until(
        lambda d: "1" in _find_post_by_text(page, edited_msg).find_element(
            By.XPATH,
            f".//div[contains(@class,'orangehrm-comment-wrapper')][contains(.,\"{initial_comment}\")]",
        ).text
    )

    # 6. Edit the comment
    comment_edit_xpath = (
        f"//div[contains(@class,'orangehrm-buzz') and contains(@class,'oxd-sheet')][contains(.,\"{edited_msg}\")]"
        f"//div[contains(@class,'orangehrm-comment-wrapper')][contains(.,\"{initial_comment}\")]//p[normalize-space()='Edit']"
    )
    comment_edit = page.wait.until(EC.element_to_be_clickable((By.XPATH, comment_edit_xpath)))
    page.click_js(comment_edit)

    edit_input_xpath = (
        f"//div[contains(@class,'orangehrm-buzz') and contains(@class,'oxd-sheet')][contains(.,\"{edited_msg}\")]"
        "//div[contains(@class,'orangehrm-comment-wrapper')]//input"
    )
    edit_comment_input = page.wait.until(EC.visibility_of_element_located((By.XPATH, edit_input_xpath)))
    page.clear_and_type(edit_comment_input, edited_comment)
    edit_comment_input.send_keys(Keys.RETURN)
    page.wait.until(EC.staleness_of(edit_comment_input))
    page.wait.until(lambda d: edited_comment in _find_post_by_text(page, edited_msg).text)

    # 7. Delete the comment
    comment_delete_xpath = (
        f"//div[contains(@class,'orangehrm-buzz') and contains(@class,'oxd-sheet')][contains(.,\"{edited_msg}\")]"
        f"//div[contains(@class,'orangehrm-comment-wrapper')][contains(.,\"{edited_comment}\")]//p[normalize-space()='Delete']"
    )
    comment_delete = page.wait.until(EC.element_to_be_clickable((By.XPATH, comment_delete_xpath)))
    page.click_js(comment_delete)

    confirm_del = page.wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".oxd-dialog-container-default button.oxd-button--label-danger"))
    )
    page.click_js(confirm_del)
    page.wait_for_toast("Success")
    page.wait.until(lambda d: edited_comment not in _find_post_by_text(page, edited_msg).text)

    # 8. Delete the post
    post = _find_post_by_text(page, edited_msg)
    menu_btn = post.find_element(By.CSS_SELECTOR, "button i.bi-three-dots")
    page.click_js(menu_btn)

    delete_post_opt = page.wait.until(
        EC.element_to_be_clickable((By.XPATH, "//li[contains(@class,'orangehrm-buzz-post-header-config-item')][contains(.,'Delete Post')]"))
    )
    page.click_js(delete_post_opt)

    confirm_del_post = page.wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".oxd-dialog-container-default button.oxd-button--label-danger"))
    )
    page.click_js(confirm_del_post)
    page.wait_for_toast("Success")
    page.wait_for_loader()

    remaining = driver.find_elements(
        By.XPATH, f"//div[contains(@class,'orangehrm-buzz')][contains(.,\"{edited_msg}\")]"
    )
    assert len(remaining) == 0
