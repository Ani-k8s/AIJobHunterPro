"""Declarative form-filler utility.

Accepts a mapping of CSS selectors to values and fills each field,
automatically detecting input type (text, textarea, select, checkbox).
"""

from __future__ import annotations

from typing import Any, Mapping

from loguru import logger
from playwright.async_api import Page

from app.browser.exceptions import FormFillError


async def fill_form(page: Page, fields: Mapping[str, Any]) -> int:
    """Fill multiple form fields on a Playwright page.

    ``fields`` is a mapping where:
    - **key** is a CSS / XPath selector.
    - **value** is the text to type, the option to select, or a bool for checkboxes.

    Args:
        page: Active Playwright page.
        fields: ``{selector: value}`` mapping.

    Returns:
        int: Number of fields successfully filled.

    Raises:
        FormFillError: If any individual field fails to fill.
    """
    filled = 0
    for selector, value in fields.items():
        try:
            element = await page.wait_for_selector(selector, timeout=5_000)
            if element is None:
                raise FormFillError(
                    f"Selector not found: {selector}",
                    details={"selector": selector},
                )

            tag = await element.evaluate("el => el.tagName.toLowerCase()")

            if tag == "select":
                await page.select_option(selector, value=str(value))
            elif tag == "textarea":
                await page.fill(selector, str(value))
            elif tag == "input":
                input_type = await element.get_attribute("type") or "text"
                if input_type in ("checkbox", "radio"):
                    if value:
                        await page.check(selector)
                    else:
                        await page.uncheck(selector)
                elif input_type == "file":
                    await page.set_input_files(selector, str(value))
                else:
                    await page.fill(selector, str(value))
            else:
                await page.fill(selector, str(value))

            filled += 1
            logger.debug(f"Filled {selector} ← {str(value)[:40]}")
        except FormFillError:
            raise
        except Exception as exc:
            raise FormFillError(
                f"Failed to fill '{selector}': {exc}",
                details={"selector": selector, "error": str(exc)},
            ) from exc

    logger.info(f"Form filler completed: {filled}/{len(fields)} fields filled")
    return filled
