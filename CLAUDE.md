# Alayna & Whisky — Instagram Content Pipeline

## Project Overview

Automated weekly Instagram content pipeline featuring:
- **Alayna** — baby girl, 10 months old, chubby cheeks, adorable expressions
- **Whisky** — fluffy Golden Retriever puppy, gentle and playful

Each week, the user provides a simple scene idea. The pipeline automatically:
1. Writes a detailed Higgsfield Soul 2.0 image prompt
2. Opens Higgsfield via Playwright and generates the image
3. Writes a Seedance 2.0 video prompt to animate the image
4. Animates it into a 9:16 vertical video on Higgsfield
5. Writes an Instagram caption with relevant hashtags
6. Saves everything into a weekly folder under `content/`

---

## Character Details (ALWAYS use these)

### Alayna (Baby Girl)
- Age: 10 months old
- Features: chubby cheeks, bright curious eyes, wispy soft hair, tiny dimpled hands
- Expressions: wonder, delight, giggles, concentration when exploring
- Clothing style: soft pastel onesies, tiny floral dresses, cozy knit outfits

### Whisky (Golden Retriever Puppy)
- Breed: Golden Retriever, puppy stage
- Coat: fluffy, golden-honey colored, slightly wavy
- Size: slightly larger than Alayna when sitting, gentle giant energy
- Personality: gentle, curious, tail always wagging, soft eyes

---

## Visual Style

- **Lighting**: warm golden hour light (soft amber/golden tones), gentle window light, no harsh shadows
- **Look**: soft cinematic, slightly warm color grade, shallow depth of field
- **Mood**: heartwarming, cozy, magical everyday moments
- **Composition**: close-ups of tiny hands + paws, wide shots showing scale, eye-level with babies
- **Background**: cozy home interiors, soft blankets, garden with soft bokeh, sunlit floors

---

## Video Specifications

- Format: 9:16 vertical (Instagram Reels)
- Duration: 8 seconds
- Resolution: 720p
- Platform target: Instagram Reels
- Animation style: subtle, gentle motion — no jarring cuts or fast movement

---

## Caption Style

- Tone: mix of funny and heartfelt, written from a loving parent's perspective
- Structure: 1-2 lines of heart, 1 funny observation, relevant emojis, hashtags
- Hashtags to always include (mix and match):
  `#BabyAndDog #GoldenRetriever #BabyLife #GoldenPuppy #BabyMoments`
  `#AlaynAndWhisky #CuteOverload #BabyAndPuppy #GoldenHour #HeartMelting`
  `#NewMom #DogMom #BabyGirl #PuppyLove #FamilyDog #TogetherForever`
  `#InstaBaby #DogBaby #GoldenRetrieverPuppy #BabyFirsts`

---

## Folder Structure

```
content/
  week-01/
    idea.txt          ← original user idea
    image_prompt.txt  ← Higgsfield Soul 2.0 prompt
    video_prompt.txt  ← Seedance 2.0 prompt
    caption.txt       ← Instagram caption + hashtags
    image.png         ← generated image (saved manually or via automation)
    video.mp4         ← generated video (saved manually or via automation)
  week-02/
    ...
  templates/
    image_prompt_template.txt
    video_prompt_template.txt
    caption_template.txt
```

---

## Weekly Workflow

### User Input
The user says something like:
> "Week 3 idea: Alayna tries to share her snack with Whisky"

### What Claude Does Automatically
1. Creates `content/week-03/` folder
2. Saves the idea to `idea.txt`
3. Generates and saves `image_prompt.txt` (Higgsfield Soul 2.0 format)
4. Opens Higgsfield via Playwright, submits prompt, waits for generation
5. Saves generated image as `image.png`
6. Generates and saves `video_prompt.txt` (Seedance 2.0 format)
7. Uses Playwright to animate image on Higgsfield, waits for video
8. Saves generated video as `video.mp4`
9. Generates and saves `caption.txt`
10. Reports back with summary and file locations

### How to Trigger
Use the custom skill command:
```
/instagram-pipeline Week 3: Alayna tries to share her snack with Whisky
```

Or simply tell Claude:
```
Week 3 idea: Alayna tries to share her snack with Whisky
```

---

## Higgsfield Platform Notes

- URL: https://higgsfield.ai
- Image model: Soul 2.0
- Video model: Seedance 2.0
- Login required: user must be logged in before running pipeline
- Playwright controls a visible browser (headful mode) so user can monitor

---

## Prompt Engineering Guidelines

### Image Prompt Formula (Soul 2.0)
```
[Scene description with Alayna and Whisky] — [specific details of action/emotion]
Shot on [camera style], [lighting description], [mood/atmosphere],
[compositional notes], photorealistic, 8K, cinematic color grade,
warm golden tones, soft bokeh background
```

### Video Prompt Formula (Seedance 2.0)
```
[Motion description — what moves, how it moves, camera movement]
Gentle [speed], [specific character motions], [environmental motion like dust motes/light rays],
maintain warm golden lighting throughout, smooth cinematic motion,
9:16 vertical frame, 8 seconds
```

---

## Setup Requirements

- Python 3.9+
- Playwright (`pip install playwright && playwright install chromium`)
- Anthropic SDK (`pip install anthropic`)
- Higgsfield account (user provides credentials or logs in manually)
- `.env` file with `ANTHROPIC_API_KEY`

---

## Files Reference

| File | Purpose |
|------|---------|
| `pipeline/instagram_pipeline.py` | Main pipeline orchestrator |
| `pipeline/prompt_generator.py` | Claude API prompt generation |
| `pipeline/higgsfield_automation.py` | Playwright automation for Higgsfield |
| `.claude/commands/instagram-pipeline.md` | Custom slash command skill |
| `content/templates/` | Prompt and caption templates |
