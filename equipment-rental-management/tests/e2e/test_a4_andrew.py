# ============================================================
# A4 E2E TESTS FOR ANDREW (Playwright)
# Workflows: checkout and return equipment, add equipment with invalid input
# Start the app first (python run.py or the docker container), it runs on port 5000
# ============================================================

import re
import uuid

from playwright.sync_api import Page, expect

BASE = "http://127.0.0.1:5000"


# helpers for testing
# data is in memory and ids are shared counters, so each test makes its own
# uniquely named data and reads the ids off the page
def unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def row_by_id(page: Page, record_id):
    """the table row whose id column is exactly record_id."""
    return page.locator(f"xpath=//tr[td[1][normalize-space()='{record_id}']]")


def add_equipment(page: Page, name, total_units=2):
    page.goto(f"{BASE}/ui/equipment")
    page.get_by_label("Name").fill(name)
    page.get_by_label("Category").fill("Camping")
    page.get_by_label("Total Units").fill(str(total_units))
    page.get_by_role("button", name="Add Equipment").click()
    row = page.locator("tr", has_text=name)
    expect(row).to_have_count(1)
    return row.locator("td").nth(0).inner_text()


def add_renter(page: Page, name):
    page.goto(f"{BASE}/ui/renters")
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(f"{name.replace(' ', '')}@example.com")
    page.get_by_role("button", name="Add Renter").click()
    row = page.locator("tr", has_text=name)
    expect(row).to_have_count(1)
    return row.locator("td").nth(0).inner_text()


# ------------------------------------------------------------
# workflow 1: check out and return equipment (success)
# ------------------------------------------------------------
def test_checkout_and_return_updates_availability(page: Page):
    """add equipment and a renter, check out one unit and see availability drop,
    then return it and see availability restored."""
    equipment_id = add_equipment(page, unique("Tent"), total_units=2)
    renter_id = add_renter(page, unique("john doe"))

    # a new item starts with every unit available
    page.goto(f"{BASE}/ui/equipment")
    cells = row_by_id(page, equipment_id).locator("td")
    expect(cells.nth(3)).to_have_text("2")
    expect(cells.nth(4)).to_have_text("2")

    # check out one unit
    page.goto(f"{BASE}/ui/rentals")
    rows_before = page.locator("table tr").count()
    page.get_by_label("Equipment ID").fill(equipment_id)
    page.get_by_label("Renter ID").fill(renter_id)
    page.get_by_role("button", name="Check Out").click()

    # the new rental is the last row and has not been returned
    expect(page.locator("table tr")).to_have_count(rows_before + 1)
    new_row = page.locator("table tr").last
    rental_id = new_row.locator("td").nth(0).inner_text()
    expect(new_row.locator("td").nth(1)).to_have_text(equipment_id)
    expect(new_row.locator("td").nth(2)).to_have_text(renter_id)
    expect(new_row.locator("td").nth(5)).to_have_text("-")

    page.goto(f"{BASE}/ui/equipment")
    expect(row_by_id(page, equipment_id).locator("td").nth(4)).to_have_text("1")

    # return it
    page.goto(f"{BASE}/ui/rentals")
    row_by_id(page, rental_id).get_by_role("button", name="Return").click()
    returned_row = row_by_id(page, rental_id)
    expect(returned_row.locator("td").nth(5)).to_have_text(re.compile(r"\d{4}-\d{2}-\d{2}"))
    expect(returned_row.get_by_role("button", name="Return")).to_have_count(0)

    page.goto(f"{BASE}/ui/equipment")
    expect(row_by_id(page, equipment_id).locator("td").nth(4)).to_have_text("2")


# ------------------------------------------------------------
# workflow 2: add equipment with invalid input (boundary)
# ------------------------------------------------------------
def test_add_equipment_rejects_missing_name_and_zero_units(page: Page):
    """the form blocks a missing name and zero units, and no equipment is created.
    the ui has no error text, validation is the browser's (required, min=1), so
    check the validity state and that no row is added."""
    page.goto(f"{BASE}/ui/equipment")
    rows_before = page.locator("table tr").count()

    # missing name
    page.get_by_label("Category").fill("Camping")
    page.get_by_role("button", name="Add Equipment").click()
    assert page.get_by_label("Name").evaluate("el => el.validity.valueMissing")

    # zero units is below min=1
    ghost = unique("ghost")
    page.get_by_label("Name").fill(ghost)
    page.get_by_label("Total Units").fill("0")
    page.get_by_role("button", name="Add Equipment").click()
    assert page.get_by_label("Total Units").evaluate("el => el.validity.rangeUnderflow")

    # nothing was created, even after a fresh load
    page.goto(f"{BASE}/ui/equipment")
    expect(page.get_by_text(ghost)).to_have_count(0)
    assert page.locator("table tr").count() == rows_before