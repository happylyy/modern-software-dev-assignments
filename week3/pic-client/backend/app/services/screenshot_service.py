from __future__ import annotations

import ipaddress
import socket
from dataclasses import dataclass
from datetime import datetime
from urllib.parse import urlparse

from playwright.async_api import Error as PlaywrightError
from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from playwright.async_api import async_playwright


@dataclass
class ScreenshotResult:
    image_bytes: bytes
    filename: str


class InvalidUrlError(ValueError):
    pass


class TargetUnreachableError(RuntimeError):
    pass


class ScreenshotTimeoutError(TimeoutError):
    pass


def _sanitize_domain(domain: str) -> str:
    safe = "".join(ch if ch.isalnum() or ch in {"-", "."} else "_" for ch in domain)
    return safe or "unknown"


def _validate_public_http_url(raw_url: str) -> tuple[str, str]:
    parsed = urlparse(raw_url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise InvalidUrlError("仅支持 http/https 协议")
    if not parsed.netloc:
        raise InvalidUrlError("URL 缺少主机名")

    host = parsed.hostname
    if not host:
        raise InvalidUrlError("URL 主机名无效")

    try:
        addresses = socket.getaddrinfo(host, None)
    except socket.gaierror as exc:
        raise TargetUnreachableError("目标网站不可访问") from exc

    for entry in addresses:
        ip_text = entry[4][0]
        ip_obj = ipaddress.ip_address(ip_text)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_reserved
            or ip_obj.is_multicast
            or ip_obj.is_unspecified
        ):
            raise InvalidUrlError("禁止访问内网或保留地址")

    return parsed.geturl(), host


async def capture_screenshot(url: str) -> ScreenshotResult:
    normalized_url, host = _validate_public_http_url(url)

    try:
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True)
            page = await browser.new_page(viewport={"width": 1366, "height": 768})
            await page.goto(normalized_url, wait_until="load", timeout=15_000)
            image_bytes = await page.screenshot(type="png")
            await browser.close()
    except PlaywrightTimeoutError as exc:
        raise ScreenshotTimeoutError("截图超时，请稍后重试") from exc
    except PlaywrightError as exc:
        raise TargetUnreachableError("目标网站不可访问") from exc
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("服务暂不可用，请稍后重试") from exc

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{_sanitize_domain(host)}_{timestamp}.png"
    return ScreenshotResult(image_bytes=image_bytes, filename=filename)
