# Instagram Content Pipeline — Alayna & Whisky

You are running the automated Instagram content pipeline for Alayna (10-month-old baby girl) and Whisky (Golden Retriever puppy). Read CLAUDE.md for all character details, style guidelines, and technical specs before proceeding.

## Input Format

The user will provide input like:
- `Week 3: Alayna tries to share her snack with Whisky`
- `Week 3 idea: Alayna crawls toward Whisky who is sleeping`
- Just the idea itself — extract the week number if present, otherwise use the next available week

## Your Job

Execute the full pipeline by running `pipeline/instagram_pipeline.py` with the provided idea. The script handles everything automatically.

**Steps to execute:**

1. Parse the week number and scene idea from `$ARGUMENTS`
2. Run the pipeline:
   ```bash
   cd /home/user/my-streamlit-app && python pipeline/instagram_pipeline.py --week <N> --idea "<scene idea>"
   ```
3. Monitor the output — the script will:
   - Create `content/week-<NN>/` folder
   - Generate and save `image_prompt.txt` using Claude API
   - Generate and save `video_prompt.txt` using Claude API  
   - Generate and save `caption.txt` using Claude API
   - Save `idea.txt`
   - Launch Playwright to open Higgsfield and generate image + video
4. After completion, report back:
   - The generated image prompt
   - The generated video prompt
   - The Instagram caption
   - File locations
   - Any issues encountered

## If Playwright / Higgsfield automation fails

Fall back gracefully:
1. Still generate and save all text files (prompts + caption)
2. Tell the user exactly what to copy-paste into Higgsfield manually
3. Provide clear step-by-step manual instructions

## Character Reminder (always apply these)

- Alayna: 10-month-old baby girl, chubby cheeks, bright eyes, soft wispy hair, pastel outfit
- Whisky: fluffy Golden Retriever puppy, honey-gold coat, gentle and tail-always-wagging
- Lighting: warm golden hour, soft amber tones, cinematic shallow depth of field
- Mood: heartwarming, cozy, magical everyday moment
- Video: 9:16 vertical, 8 seconds, 720p, Seedance 2.0, gentle subtle motion
