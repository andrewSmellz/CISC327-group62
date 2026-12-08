# ============================================================
# A4 E2E TESTS FOR ANDREW (Playwright)
# Workflows: check out and return equipment, add equipment with invalid input
# ============================================================

import re

from playwright.sync_api import Page, expect

BASE = "http://127.0.0.1:5000"


#helpers
def last_row(page: Page):
    """the last row of the table, which is the newest record."""
    return page.locator("table tr").last


def add_equipment(page: Page, name, total_units):
    """add equipment through the form and return its id."""
    page.goto(f"{BASE}/ui/equipment")
    rows_before = page.locator("table tr").count()
    page.get_by_label("Name").fill(name)
    page.get_by_label("Category").fill("Camping")
    page.get_by_label("Total Units").fill(str(total_units))
    page.get_by_role("button", name="Add Equipment").click()
    expect(page.locator("table tr")).to_have_count(rows_before + 1)
    return last_row(page).locator("td").nth(0).inner_text()


def add_renter(page: Page, name, email):
    """add a renter through the form and return their id."""
    page.goto(f"{BASE}/ui/renters")
    rows_before = page.locator("table tr").count()
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Add Renter").click()
    expect(page.locator("table tr")).to_have_count(rows_before + 1)
    return last_row(page).locator("td").nth(0).inner_text()


# workflow 1 (success): check out and return equipment
def test_checkout_and_return_updates_availability(page: Page):
    equipment_id = add_equipment(page, "Tent", 5)
    renter_id = add_renter(page, "John Doe", "john@example.com")

    # a new item starts with all units available
    page.goto(f"{BASE}/ui/equipment")
    expect(last_row(page).locator("td").nth(3)).to_have_text("5")
    expect(last_row(page).locator("td").nth(4)).to_have_text("5")

    # check out one unit
    page.goto(f"{BASE}/ui/rentals")
    rows_before = page.locator("table tr").count()
    page.get_by_label("Equipment ID").fill(equipment_id)
    page.get_by_label("Renter ID").fill(renter_id)
    page.get_by_role("button", name="Check Out").click()

    # the new rental shows up, not returned yet
    expect(page.locator("table tr")).to_have_count(rows_before + 1)
    expect(last_row(page).locator("td").nth(1)).to_have_text(equipment_id)
    expect(last_row(page).locator("td").nth(2)).to_have_text(renter_id)
    expect(last_row(page).locator("td").nth(5)).to_have_text("-")

    # availability dropped to 4
    page.goto(f"{BASE}/ui/equipment")
    expect(last_row(page).locator("td").nth(4)).to_have_text("4")

    # return it
    page.goto(f"{BASE}/ui/rentals")
    last_row(page).get_by_role("button", name="Return").click()

    # the return date is filled in and the Return button is gone
    expect(last_row(page).locator("td").nth(5)).to_have_text(re.compile(r"\d{4}-\d{2}-\d{2}"))
    expect(last_row(page).get_by_role("button", name="Return")).to_have_count(0)

    # availability is back to 5
    page.goto(f"{BASE}/ui/equipment")
    expect(last_row(page).locator("td").nth(4)).to_have_text("5")


# workflow 2 (invalid input): add equipment with a missing name and zero units
def test_add_equipment_rejects_missing_name_and_zero_units(page: Page):
    page.goto(f"{BASE}/ui/equipment")
    rows_before = page.locator("table tr").count()

    # missing name: the browser blocks the form
    page.get_by_label("Category").fill("Camping")
    page.get_by_role("button", name="Add Equipment").click()
    expect(page.locator("input[name=name]:invalid")).to_have_count(1)

    # zero units: below the minimum of 1, the browser blocks the form
    page.get_by_label("Name").fill("Ghost")
    page.get_by_label("Total Units").fill("0")
    page.get_by_role("button", name="Add Equipment").click()
    expect(page.locator("input[name=total_units]:invalid")).to_have_count(1)

    # nothing was added, even after a reload
    page.goto(f"{BASE}/ui/equipment")
    expect(page.locator("table tr")).to_have_count(rows_before)