import re

from playwright.sync_api import Page, expect

BASE = "http://127.0.0.1:5000"


def rows(page: Page):
    return page.locator("table tr")


def row_with(page: Page, text):
    return rows(page).filter(has_text=text)


def add_equipment(page: Page, name, total_units=1):
    page.goto(f"{BASE}/ui/equipment")
    before = rows(page).count()
    page.get_by_label("Name").fill(name)
    page.get_by_label("Category").fill("Tools")
    page.get_by_label("Total Units").fill(str(total_units))
    page.get_by_role("button", name="Add Equipment").click()
    expect(rows(page)).to_have_count(before + 1)
    return rows(page).last.locator("td").nth(0).inner_text()


def add_renter(page: Page, name, email):
    page.goto(f"{BASE}/ui/renters")
    before = rows(page).count()
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Add Renter").click()
    expect(rows(page)).to_have_count(before + 1)
    return rows(page).last.locator("td").nth(0).inner_text()


def test_register_and_remove_renter(page: Page):
    page.goto(f"{BASE}/ui/renters")
    before = rows(page).count()

    renter_id = add_renter(page, "Jane Smith", "jane@example.com")

    new_row = rows(page).last
    expect(new_row.locator("td").nth(0)).to_have_text(renter_id)
    expect(new_row.locator("td").nth(1)).to_have_text("Jane Smith")
    expect(new_row.locator("td").nth(2)).to_have_text("jane@example.com")
    expect(new_row.locator("td").nth(3)).to_have_text(re.compile(r"\d{4}-\d{2}-\d{2}"))

    new_row.get_by_role("button", name="Delete").click()

    expect(rows(page)).to_have_count(before)
    page.goto(f"{BASE}/ui/renters")
    expect(row_with(page, "jane@example.com")).to_have_count(0)


def test_checkout_of_deleted_equipment_creates_no_rental(page: Page):
    equipment_id = add_equipment(page, "Pressure Washer")
    renter_id = add_renter(page, "Sam Lee", "sam@example.com")

    page.goto(f"{BASE}/ui/equipment")
    rows(page).last.get_by_role("button", name="Delete").click()
    expect(row_with(page, "Pressure Washer")).to_have_count(0)

    page.goto(f"{BASE}/ui/rentals")
    before = rows(page).count()
    page.get_by_label("Equipment ID").fill(equipment_id)
    page.get_by_label("Renter ID").fill(renter_id)
    page.get_by_role("button", name="Check Out").click()

    expect(page).to_have_url(f"{BASE}/ui/rentals")
    expect(rows(page)).to_have_count(before)
    page.goto(f"{BASE}/ui/rentals")
    expect(rows(page)).to_have_count(before)
