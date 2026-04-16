"""
Instagram Content Pipeline — Alayna & Whisky
============================================

Main orchestrator. Run with:
    python pipeline/instagram_pipeline.py --week 3 --idea "Alayna tries to share her snack with Whisky"

Or in prompt-only mode (skip Playwright automation):
    python pipeline/instagram_pipeline.py --week 3 --idea "..." --prompts-only
"""

import argparse
import os
import sys
from pathlib import Path

# Allow running from repo root or from pipeline/ directory
sys.path.insert(0, str(Path(__file__).parent.parent))

import anthropic

from pipeline.prompt_generator import generate_image_prompt, generate_video_prompt, generate_caption


CONTENT_DIR = Path(__file__).parent.parent / "content"


def get_week_dir(week_num: int) -> Path:
    folder = CONTENT_DIR / f"week-{week_num:02d}"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def save_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")
    print(f"  Saved: {path}")


def print_separator(char: str = "─", width: int = 60) -> None:
    print(char * width)


def run_pipeline(week_num: int, idea: str, prompts_only: bool = False) -> dict:
    """
    Full pipeline: generate prompts, optionally automate Higgsfield.
    Returns dict with all generated content.
    """
    print_separator("═")
    print(f"  ALAYNA & WHISKY — WEEK {week_num:02d}")
    print(f"  Idea: {idea}")
    print_separator("═")

    # Setup
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY not set in environment.")
        print("Add it to your .env file or export it in your shell.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)
    week_dir = get_week_dir(week_num)

    results = {
        "week": week_num,
        "idea": idea,
        "week_dir": str(week_dir),
        "image_prompt": None,
        "video_prompt": None,
        "caption": None,
        "image_saved": False,
        "video_saved": False,
    }

    # Step 1 — Save idea
    print("\n[1/5] Saving idea ...")
    save_text(week_dir / "idea.txt", idea)

    # Step 2 — Generate image prompt
    print("\n[2/5] Generating Higgsfield Soul 2.0 image prompt ...")
    image_prompt = generate_image_prompt(idea, client)
    save_text(week_dir / "image_prompt.txt", image_prompt)
    results["image_prompt"] = image_prompt
    print(f"\n  IMAGE PROMPT:\n  {image_prompt}\n")

    # Step 3 — Generate video prompt
    print("[3/5] Generating Seedance 2.0 video prompt ...")
    video_prompt = generate_video_prompt(idea, image_prompt, client)
    save_text(week_dir / "video_prompt.txt", video_prompt)
    results["video_prompt"] = video_prompt
    print(f"\n  VIDEO PROMPT:\n  {video_prompt}\n")

    # Step 4 — Generate Instagram caption
    print("[4/5] Writing Instagram caption ...")
    caption = generate_caption(idea, client)
    save_text(week_dir / "caption.txt", caption)
    results["caption"] = caption
    print(f"\n  CAPTION:\n{caption}\n")

    # Step 5 — Higgsfield automation (unless --prompts-only)
    if prompts_only:
        print("[5/5] Skipping Playwright automation (--prompts-only mode).")
        print_manual_instructions(week_dir, image_prompt, video_prompt)
    else:
        print("[5/5] Launching Higgsfield automation via Playwright ...")
        try:
            from pipeline.higgsfield_automation import run_image_generation, run_video_generation

            image_path = week_dir / "image.png"
            video_path = week_dir / "video.mp4"

            # Generate image
            print("\n  Generating image on Higgsfield Soul 2.0 ...")
            image_ok = run_image_generation(image_prompt, image_path, headless=False)
            results["image_saved"] = image_ok
            if image_ok:
                print(f"  Image saved: {image_path}")
            else:
                print("  Image generation failed — falling back to manual instructions.")
                print_manual_instructions(week_dir, image_prompt, video_prompt)

            # Generate video (only if image succeeded)
            if image_ok:
                print("\n  Generating video on Higgsfield Seedance 2.0 ...")
                video_ok = run_video_generation(video_prompt, image_path, video_path, headless=False)
                results["video_saved"] = video_ok
                if video_ok:
                    print(f"  Video saved: {video_path}")
                else:
                    print("  Video generation failed — falling back to manual instructions.")
                    print_manual_instructions(week_dir, image_prompt, video_prompt, skip_image=True)

        except ImportError as e:
            print(f"  Playwright not available: {e}")
            print("  Run: pip install playwright && playwright install chromium")
            print_manual_instructions(week_dir, image_prompt, video_prompt)

    # Summary
    print_separator("═")
    print(f"  WEEK {week_num:02d} COMPLETE")
    print_separator("═")
    print(f"  Folder: {week_dir}")
    print(f"  Files:  idea.txt, image_prompt.txt, video_prompt.txt, caption.txt")
    if results["image_saved"]:
        print(f"          image.png")
    if results["video_saved"]:
        print(f"          video.mp4")
    print_separator()

    return results


def print_manual_instructions(
    week_dir: Path,
    image_prompt: str,
    video_prompt: str,
    skip_image: bool = False,
) -> None:
    print_separator()
    print("  MANUAL STEPS — Copy these into Higgsfield:")
    print_separator()

    if not skip_image:
        print("\n  STEP A — Generate Image (Soul 2.0):")
        print("  1. Go to https://higgsfield.ai")
        print("  2. Select Soul 2.0 / Image generation")
        print("  3. Paste this prompt:")
        print(f"\n     {image_prompt}\n")
        print(f"  4. Save the image to: {week_dir / 'image.png'}")

    print("\n  STEP B — Generate Video (Seedance 2.0):")
    print("  1. Go to https://higgsfield.ai")
    print("  2. Select Seedance 2.0 / Video generation")
    print("  3. Upload your generated image")
    print("  4. Set aspect ratio to 9:16, duration 8 seconds")
    print("  5. Paste this prompt:")
    print(f"\n     {video_prompt}\n")
    print(f"  6. Save the video to: {week_dir / 'video.mp4'}")
    print_separator()


def main():
    parser = argparse.ArgumentParser(
        description="Alayna & Whisky Instagram Content Pipeline"
    )
    parser.add_argument(
        "--week", type=int, required=True, help="Week number (e.g. 3)"
    )
    parser.add_argument(
        "--idea", type=str, required=True, help="Scene idea (e.g. 'Alayna crawls toward Whisky')"
    )
    parser.add_argument(
        "--prompts-only",
        action="store_true",
        help="Generate prompts and captions only; skip Playwright automation",
    )
    args = parser.parse_args()

    # Load .env if present
    env_file = Path(__file__).parent.parent / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())

    run_pipeline(args.week, args.idea, prompts_only=args.prompts_only)


if __name__ == "__main__":
    main()
