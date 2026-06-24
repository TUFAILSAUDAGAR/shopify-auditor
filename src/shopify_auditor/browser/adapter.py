from __future__ import annotations

from typing import Any

from playwright.async_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    async_playwright,
)


class PlaywrightAdapter:
    """
    Async wrapper around Playwright used by browser-dependent collectors.

    Collectors that set ``requires_browser = True`` receive an initialised
    PlaywrightAdapter instance via ``CollectionContext.options['browser']``.

    Usage:
        async with PlaywrightAdapter(headless=True) as browser:
            await browser.navigate("https://store.myshopify.com")
            data_layer = await browser.capture_data_layer()
    """

    def __init__(
        self,
        *,
        headless: bool = True,
        timeout_ms: int = 30_000,
        browser_type: str = "chromium",
    ) -> None:
        self._headless = headless
        self._timeout_ms = timeout_ms
        self._browser_type = browser_type

        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    # ─── Lifecycle ────────────────────────────────────────────────────────────

    async def start(self) -> None:
        """Launch Playwright and open a browser context."""
        self._playwright = await async_playwright().start()
        launcher = getattr(self._playwright, self._browser_type)
        self._browser = await launcher.launch(headless=self._headless)
        self._context = await self._browser.new_context(
            user_agent=(
                "Mozilla/5.0 (compatible; ShopifyAuditor/1.0; "
                "+https://github.com/vireo-systems/shopify-auditor)"
            )
        )
        self._page = await self._context.new_page()
        self._page.set_default_timeout(self._timeout_ms)

    async def stop(self) -> None:
        """Close the browser and stop Playwright."""
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    # ─── Page interactions ────────────────────────────────────────────────────

    async def navigate(self, url: str) -> None:
        """Navigate to a URL and wait for network idle."""
        assert self._page is not None, "Call start() first."
        await self._page.goto(url, wait_until="networkidle")

    async def evaluate(self, script: str) -> Any:
        """Evaluate a JavaScript expression in the page context."""
        assert self._page is not None, "Call start() first."
        return await self._page.evaluate(script)

    async def capture_data_layer(self) -> list[dict[str, Any]]:
        """
        Return the contents of the GTM dataLayer array from the current page.

        Returns an empty list if dataLayer is not defined.
        """
        result = await self.evaluate("() => window.dataLayer ?? []")
        return result if isinstance(result, list) else []

    async def capture_shopify_analytics(self) -> dict[str, Any]:
        """
        Return the Shopify analytics object from the current page.

        Returns an empty dict if not defined (non-Shopify page).
        """
        result = await self.evaluate("() => window.ShopifyAnalytics ?? {}")
        return result if isinstance(result, dict) else {}

    async def get_network_requests(self, url_pattern: str) -> list[str]:
        """
        Stub — returns collected request URLs matching a substring pattern.

        Full implementation attaches a ``page.on('request', ...)`` listener
        before navigation.
        """
        # TODO: implement via page.route / request interception
        return []

    async def screenshot(self, path: str) -> None:
        """Capture a full-page screenshot to ``path``."""
        assert self._page is not None, "Call start() first."
        await self._page.screenshot(path=path, full_page=True)

    # ─── Context manager support ──────────────────────────────────────────────

    async def __aenter__(self) -> "PlaywrightAdapter":
        await self.start()
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.stop()
