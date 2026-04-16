"""
Higgsfield Automation — Playwright-based browser automation for Higgsfield.ai.

Handles:
  - Opening Higgsfield Soul 2.0 for image generation
  - Submitting image prompt and downloading result
  - Opening Seedance 2.0 for video generation
  - Uploading generated image and submitting video prompt
  - Downloading final video
"""

import asyncio
import time
from pathlib import Path

from playwright.async_api import async_playwright, Page, TimeoutError as PlaywrightTimeout

HIGGSFIELD_URL = "https://higgsfield.ai"
IMAGE_GENERATE_TIMEOUT = 180_000   # 3 minutes for image generation
VIDEO_GENERATE_TIMEOUT = 300_000   # 5 minutes for video generation
NAV_TIMEOUT = 30_000


async def wait_and_click(page: Page, selector: str, timeout: int = NAV_TIMEOUT) -> None:
    await page.wait_for_selector(selector, timeout=timeout)
    await page.click(selector)


async def generate_image_on_higgsfield(
    image_prompt: str,
    output_path: Path,
    headless: bool = False,
) -> bool:
    """
    Open Higgsfield Soul 2.0, submit the image prompt, wait for generation,
    and save the result to output_path.

    Returns True on success, False on failure.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless, slow_mo=500)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 900},
            accept_downloads=True,
        )
        page = await context.new_page()

        try:
            print(f"[Higgsfield] Navigating to {HIGGSFIELD_URL} ...")
            await page.goto(HIGGSFIELD_URL, timeout=NAV_TIMEOUT)
            await page.wait_for_load_state("networkidle", timeout=NAV_TIMEOUT)

            # Look for Soul 2.0 / image generation entry point
            # Selectors below are best-guess — update if Higgsfield UI changes
            print("[Higgsfield] Looking for Soul 2.0 image tool ...")
            soul_selectors = [
                'text=Soul 2.0',
                'text=Image',
                '[data-testid="soul-image"]',
                'a[href*="soul"]',
                'button:has-text("Soul")',
            ]
            for sel in soul_selectors:
                try:
                    await page.click(sel, timeout=5_000)
                    print(f"[Higgsfield] Clicked: {sel}")
                    break
                except PlaywrightTimeout:
                    continue

            await page.wait_for_load_state("networkidle", timeout=NAV_TIMEOUT)

            # Find prompt textarea and fill it
            print("[Higgsfield] Entering image prompt ...")
            prompt_selectors = [
                'textarea[placeholder*="prompt"]',
                'textarea[placeholder*="Describe"]',
                'textarea[placeholder*="Enter"]',
                'textarea',
                '[contenteditable="true"]',
            ]
            prompt_filled = False
            for sel in prompt_selectors:
                try:
                    await page.wait_for_selector(sel, timeout=5_000)
                    await page.fill(sel, image_prompt)
                    prompt_filled = True
                    print(f"[Higgsfield] Prompt filled via: {sel}")
                    break
                except PlaywrightTimeout:
                    continue

            if not prompt_filled:
                print("[Higgsfield] ERROR: Could not find prompt input field.")
                return False

            # Click generate button
            generate_selectors = [
                'button:has-text("Generate")',
                'button[type="submit"]',
                'button:has-text("Create")',
                '[data-testid="generate-btn"]',
            ]
            for sel in generate_selectors:
                try:
                    await page.click(sel, timeout=5_000)
                    print(f"[Higgsfield] Generate clicked via: {sel}")
                    break
                except PlaywrightTimeout:
                    continue

            # Wait for image to appear
            print(f"[Higgsfield] Waiting up to {IMAGE_GENERATE_TIMEOUT // 1000}s for image ...")
            image_selectors = [
                'img[data-generated]',
                '.generated-image img',
                '[data-testid="output-image"] img',
                'img[src*="output"]',
                'img[src*="generated"]',
                'img[src*="result"]',
            ]
            image_found = False
            for sel in image_selectors:
                try:
                    await page.wait_for_selector(sel, timeout=IMAGE_GENERATE_TIMEOUT)
                    # Download/save the image
                    img_src = await page.get_attribute(sel, "src")
                    if img_src:
                        # Use Playwright's fetch to download
                        response = await page.request.get(img_src)
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        output_path.write_bytes(await response.body())
                        print(f"[Higgsfield] Image saved to {output_path}")
                        image_found = True
                        break
                except PlaywrightTimeout:
                    continue

            if not image_found:
                # Try right-click download as fallback
                print("[Higgsfield] Trying download button fallback ...")
                download_selectors = [
                    'button:has-text("Download")',
                    '[aria-label="Download"]',
                    '[data-testid="download"]',
                ]
                for sel in download_selectors:
                    try:
                        async with page.expect_download(timeout=IMAGE_GENERATE_TIMEOUT) as dl_info:
                            await page.click(sel, timeout=10_000)
                        download = await dl_info.value
                        await download.save_as(str(output_path))
                        print(f"[Higgsfield] Image downloaded to {output_path}")
                        image_found = True
                        break
                    except Exception:
                        continue

            return image_found

        except Exception as e:
            print(f"[Higgsfield] Image generation error: {e}")
            return False
        finally:
            await browser.close()


async def generate_video_on_higgsfield(
    video_prompt: str,
    image_path: Path,
    output_path: Path,
    headless: bool = False,
) -> bool:
    """
    Open Higgsfield Seedance 2.0, upload image, submit video prompt,
    wait for generation, and save the result to output_path.

    Returns True on success, False on failure.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless, slow_mo=500)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 900},
            accept_downloads=True,
        )
        page = await context.new_page()

        try:
            print(f"[Higgsfield] Navigating to {HIGGSFIELD_URL} for video generation ...")
            await page.goto(HIGGSFIELD_URL, timeout=NAV_TIMEOUT)
            await page.wait_for_load_state("networkidle", timeout=NAV_TIMEOUT)

            # Navigate to Seedance 2.0 / video section
            print("[Higgsfield] Looking for Seedance 2.0 video tool ...")
            video_selectors = [
                'text=Seedance 2.0',
                'text=Seedance',
                'text=Video',
                '[data-testid="seedance"]',
                'a[href*="seedance"]',
                'button:has-text("Video")',
            ]
            for sel in video_selectors:
                try:
                    await page.click(sel, timeout=5_000)
                    print(f"[Higgsfield] Clicked: {sel}")
                    break
                except PlaywrightTimeout:
                    continue

            await page.wait_for_load_state("networkidle", timeout=NAV_TIMEOUT)

            # Upload image
            print(f"[Higgsfield] Uploading image: {image_path} ...")
            upload_selectors = [
                'input[type="file"]',
                '[data-testid="image-upload"]',
                'button:has-text("Upload")',
            ]
            uploaded = False
            for sel in upload_selectors:
                try:
                    file_input = page.locator(sel).first
                    await file_input.set_input_files(str(image_path), timeout=10_000)
                    uploaded = True
                    print(f"[Higgsfield] Image uploaded via: {sel}")
                    break
                except Exception:
                    continue

            if not uploaded:
                print("[Higgsfield] WARNING: Could not upload image automatically.")

            # Fill video prompt
            print("[Higgsfield] Entering video prompt ...")
            prompt_selectors = [
                'textarea[placeholder*="prompt"]',
                'textarea[placeholder*="Describe"]',
                'textarea[placeholder*="motion"]',
                'textarea',
                '[contenteditable="true"]',
            ]
            for sel in prompt_selectors:
                try:
                    await page.wait_for_selector(sel, timeout=5_000)
                    await page.fill(sel, video_prompt)
                    print(f"[Higgsfield] Video prompt filled via: {sel}")
                    break
                except PlaywrightTimeout:
                    continue

            # Set 9:16 aspect ratio if option exists
            try:
                await page.click('text=9:16', timeout=3_000)
                print("[Higgsfield] Set 9:16 aspect ratio")
            except PlaywrightTimeout:
                pass

            # Click generate
            generate_selectors = [
                'button:has-text("Generate")',
                'button:has-text("Animate")',
                'button[type="submit"]',
                '[data-testid="generate-btn"]',
            ]
            for sel in generate_selectors:
                try:
                    await page.click(sel, timeout=5_000)
                    print(f"[Higgsfield] Video generate clicked via: {sel}")
                    break
                except PlaywrightTimeout:
                    continue

            # Wait for video output
            print(f"[Higgsfield] Waiting up to {VIDEO_GENERATE_TIMEOUT // 1000}s for video ...")
            video_selectors_output = [
                'video[src]',
                '[data-testid="output-video"] video',
                '.generated-video video',
            ]
            video_found = False
            for sel in video_selectors_output:
                try:
                    await page.wait_for_selector(sel, timeout=VIDEO_GENERATE_TIMEOUT)
                    video_src = await page.get_attribute(sel, "src")
                    if video_src:
                        response = await page.request.get(video_src)
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        output_path.write_bytes(await response.body())
                        print(f"[Higgsfield] Video saved to {output_path}")
                        video_found = True
                        break
                except PlaywrightTimeout:
                    continue

            if not video_found:
                # Try download button fallback
                download_selectors = [
                    'button:has-text("Download")',
                    '[aria-label="Download"]',
                    '[data-testid="download"]',
                ]
                for sel in download_selectors:
                    try:
                        async with page.expect_download(timeout=VIDEO_GENERATE_TIMEOUT) as dl_info:
                            await page.click(sel, timeout=10_000)
                        download = await dl_info.value
                        await download.save_as(str(output_path))
                        print(f"[Higgsfield] Video downloaded to {output_path}")
                        video_found = True
                        break
                    except Exception:
                        continue

            return video_found

        except Exception as e:
            print(f"[Higgsfield] Video generation error: {e}")
            return False
        finally:
            await browser.close()


def run_image_generation(image_prompt: str, output_path: Path, headless: bool = False) -> bool:
    return asyncio.run(generate_image_on_higgsfield(image_prompt, output_path, headless))


def run_video_generation(
    video_prompt: str, image_path: Path, output_path: Path, headless: bool = False
) -> bool:
    return asyncio.run(
        generate_video_on_higgsfield(video_prompt, image_path, output_path, headless)
    )
