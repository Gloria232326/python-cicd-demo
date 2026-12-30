"""E2E tests for the weekly todo booklet (core user journeys).

Target page defaults to the published GitHub Pages site and can be overridden
with the BOOKLET_URL environment variable.
"""

from __future__ import annotations

import json
import os
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Page, expect, sync_playwright

BOOKLET_URL = os.environ.get(
    "BOOKLET_URL", "https://gloria232326.github.io/weekly-todo-booklet/"
)
STORAGE_KEY = "weekly_todo_booklet_v1"


@pytest.fixture(scope="session")
def browser() -> Any:
    with sync_playwright() as pw:
        # 本地优先复用系统 Edge；CI 中不存在时使用 Playwright 自带 Chromium
        edge = Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
        kwargs: dict[str, Any] = {"headless": True}
        if edge.exists():
            kwargs["executable_path"] = str(edge)
        yield pw.chromium.launch(**kwargs)


@pytest.fixture
def page(browser: Any) -> Any:
    context = browser.new_context(accept_downloads=True, locale="zh-CN")
    p = context.new_page()
    p.goto(BOOKLET_URL, wait_until="networkidle")
    yield p
    context.close()


def week_dates(page: Page) -> list[str]:
    """Return the seven dates shown in the current week (Monday to Sunday)."""
    return page.locator(".day-form").evaluate_all("els => els.map(e => e.dataset.date)")


def seed(page: Page, items: list[dict[str, Any]]) -> None:
    """Inject todo items into localStorage and reload the page."""
    page.evaluate(
        "([k, v]) => localStorage.setItem(k, v)",
        [STORAGE_KEY, json.dumps(items, ensure_ascii=False)],
    )
    page.reload(wait_until="networkidle")


def add_todo(page: Page, day_index: int, text: str) -> None:
    form = page.locator(".day-form").nth(day_index)
    form.locator("input").fill(text)
    form.locator("button").click()


def stat_values(page: Page) -> list[str | None]:
    return page.locator("#summary .stat b").all_text_contents()


# --- 链路一：本周记录（可编辑） ---


def test_a1_week_render(page: Page) -> None:
    dates = week_dates(page)
    assert len(dates) == 7
    assert date.fromisoformat(dates[0]).weekday() == 0
    assert (date.fromisoformat(dates[6]) - date.fromisoformat(dates[0])).days == 6
    assert page.locator(".day-name").all_text_contents() == [
        "周一", "周二", "周三", "周四", "周五", "周六", "周日",
    ]
    assert page.locator(".day.today").count() == 1
    assert page.locator(".badge", has_text="今天").count() == 1
    assert stat_values(page) == ["0", "0", "0%"]


def test_a2_add_todo(page: Page) -> None:
    add_todo(page, 0, "完成周报")
    day = page.locator(".day").nth(0)
    assert day.locator(".todo .text").all_text_contents() == ["完成周报"]
    assert stat_values(page)[0] == "1"
    assert day.locator(".day-form input").input_value() == ""


def test_a3_toggle_done(page: Page) -> None:
    add_todo(page, 0, "完成周报")
    day = page.locator(".day").nth(0)
    checkbox = day.locator('.todo input[type="checkbox"]').first
    checkbox.check()
    assert checkbox.is_checked()
    assert "done" in (day.locator(".todo").first.get_attribute("class") or "")
    assert stat_values(page) == ["1", "1", "100%"]
    assert "100%" in (page.locator("#summary .bar i").get_attribute("style") or "")


def test_a5_delete_todo(page: Page) -> None:
    add_todo(page, 1, "会议记录")
    day = page.locator(".day").nth(1)
    day.locator(".todo .del").click()
    assert day.locator(".todo").count() == 0
    assert stat_values(page)[0] == "0"


def test_a7_cross_week_isolation(page: Page) -> None:
    dates = week_dates(page)
    last_week = (date.fromisoformat(dates[0]) - timedelta(days=7)).isoformat()
    next_week = (date.fromisoformat(dates[6]) + timedelta(days=1)).isoformat()
    seed(page, [
        {"id": "prev", "date": last_week, "text": "上周任务", "done": False},
        {"id": "next", "date": next_week, "text": "下周任务", "done": False},
    ])
    assert page.locator(".day-body .todo").count() == 0
    assert stat_values(page)[0] == "0"


def test_a9_persistence(page: Page) -> None:
    add_todo(page, 2, "持久化任务")
    day = page.locator(".day").nth(2)
    day.locator('.todo input[type="checkbox"]').first.check()
    stored = page.evaluate("k => JSON.parse(localStorage.getItem(k))", STORAGE_KEY)
    assert len(stored) == 1
    assert stored[0]["text"] == "持久化任务" and stored[0]["done"] is True
    page.reload(wait_until="networkidle")
    day = page.locator(".day").nth(2)
    assert day.locator(".todo .text").all_text_contents() == ["持久化任务"]
    assert day.locator('.todo input[type="checkbox"]').first.is_checked()


# --- 链路二：历史记录（只读） ---


def test_b1_tab_switch(page: Page) -> None:
    page.locator('[data-tab="history"]').click()
    assert page.locator("#historyView").is_visible()
    assert not page.locator("#currentView").is_visible()
    assert "active" in (page.locator('[data-tab="history"]').get_attribute("class") or "")
    page.locator('[data-tab="current"]').click()
    assert page.locator("#currentView").is_visible()
    assert not page.locator("#historyView").is_visible()


def test_b2_weekly_archive(page: Page) -> None:
    dates = week_dates(page)
    monday = date.fromisoformat(dates[0])
    last_week = (monday - timedelta(days=7)).isoformat()
    two_weeks_ago = (monday - timedelta(days=14)).isoformat()
    seed(page, [
        {"id": "cur", "date": dates[0], "text": "本周任务", "done": False},
        {"id": "w1", "date": last_week, "text": "上周任务", "done": True},
        {"id": "w2", "date": two_weeks_ago, "text": "上上周任务", "done": False},
    ])
    page.locator('[data-tab="history"]').click()
    blocks = page.locator(".week-block")
    assert blocks.count() == 2
    # 按周倒序：最近的上周在前，更早的上上周在后
    assert "上周任务" in blocks.nth(0).inner_text()
    assert "上上周任务" in blocks.nth(1).inner_text()
    assert "本周任务" not in page.locator("#historyList").inner_text()


def test_b3_history_readonly(page: Page) -> None:
    dates = week_dates(page)
    last_week = (date.fromisoformat(dates[0]) - timedelta(days=7)).isoformat()
    seed(page, [{"id": "w1", "date": last_week, "text": "只读任务", "done": True}])
    page.locator('[data-tab="history"]').click()
    checkboxes = page.locator("#historyView input[type='checkbox']")
    assert checkboxes.count() == 1 and checkboxes.first.is_disabled()
    assert page.locator("#historyView .day-form").count() == 0
    assert page.locator("#historyView .del").count() == 0
    assert page.locator("#historyList .readonly-tag").count() >= 1


# --- 链路三：JSON 备份 ---


def test_c1_export(page: Page) -> None:
    add_todo(page, 0, "导出任务")
    with page.expect_download() as download_info:
        page.locator("#exportBtn").click()
    download = download_info.value
    assert download.suggested_filename.startswith("weekly-todo-booklet-")
    assert download.suggested_filename.endswith(".json")
    payload = json.loads(Path(download.path()).read_text(encoding="utf-8"))
    assert payload["version"] == 1 and "exportedAt" in payload
    assert len(payload["items"]) == 1
    assert payload["items"][0]["text"] == "导出任务"


def test_c2_import_merge(page: Page, tmp_path: Path) -> None:
    dates = week_dates(page)
    add_todo(page, 0, "原有任务")
    original_id = page.evaluate(
        "k => JSON.parse(localStorage.getItem(k))[0].id", STORAGE_KEY
    )
    backup = {
        "version": 1,
        "items": [
            {"id": original_id, "date": dates[0], "text": "原有任务（已更新）", "done": True},
            {"id": "new-import", "date": dates[0], "text": "导入的新任务", "done": False},
        ],
    }
    file_path = tmp_path / "backup.json"
    file_path.write_text(json.dumps(backup), encoding="utf-8")
    page.locator("#importFile").set_input_files(str(file_path))
    expect(page.locator("#toast")).to_contain_text("新增 1 条，更新 1 条")
    assert page.locator(".day").nth(0).locator(".todo").count() == 2
    stored = page.evaluate("k => JSON.parse(localStorage.getItem(k))", STORAGE_KEY)
    assert len(stored) == 2
    updated = next(item for item in stored if item["id"] == original_id)
    assert updated["text"] == "原有任务（已更新）" and updated["done"] is True


def test_c3_invalid_import(page: Page, tmp_path: Path) -> None:
    add_todo(page, 0, "保留任务")
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{not valid json", encoding="utf-8")
    dialogs: list[str] = []

    def handle_dialog(dialog: Any) -> None:
        dialogs.append(dialog.message)
        dialog.accept()

    page.on("dialog", handle_dialog)
    page.locator("#importFile").set_input_files(str(bad_file))
    assert len(dialogs) == 1 and "导入失败" in dialogs[0]
    assert page.locator(".day").nth(0).locator(".todo .text").all_text_contents() == ["保留任务"]
