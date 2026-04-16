"""
Prompt Generator — uses Claude API to create Higgsfield + caption content.
"""

import anthropic

SYSTEM_PROMPT = """You are a creative director specializing in heartwarming baby-and-pet content for Instagram.

You are creating content for a recurring series featuring:
- ALAYNA: a 10-month-old baby girl with chubby cheeks, bright curious eyes, wispy soft hair,
  tiny dimpled hands. Always in soft pastel onesies, tiny floral dresses, or cozy knit outfits.
- WHISKY: a fluffy Golden Retriever puppy with honey-gold slightly wavy coat, slightly larger
  than Alayna when sitting, always gentle, curious, tail always wagging, soft brown eyes.

Visual style rules (ALWAYS apply):
- Warm golden hour lighting: soft amber/golden tones, no harsh shadows
- Soft cinematic look, slightly warm color grade, shallow depth of field
- Cozy home interiors, soft blankets, garden with soft bokeh, sunlit floors
- Close-ups of tiny hands + paws, and wide shots showing the size scale between them
- Photorealistic, 8K quality imagery

Your output must be precise, vivid, and optimized for AI image/video generation models."""


def generate_image_prompt(idea: str, client: anthropic.Anthropic) -> str:
    """Generate a Higgsfield Soul 2.0 image prompt from a scene idea."""
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""Write a detailed Higgsfield Soul 2.0 image generation prompt for this scene:

Scene idea: {idea}

Requirements:
- Describe Alayna and Whisky with their exact character details
- Specify the exact action/emotion happening in the scene
- Include warm golden hour lighting details
- Include cinematic composition notes (camera angle, depth of field, framing)
- End with: photorealistic, 8K, cinematic color grade, warm golden tones, soft bokeh background
- Keep it under 150 words but make every word count
- Output ONLY the prompt text, nothing else""",
            }
        ],
    )
    return response.content[0].text.strip()


def generate_video_prompt(idea: str, image_prompt: str, client: anthropic.Anthropic) -> str:
    """Generate a Seedance 2.0 video animation prompt."""
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""Write a Seedance 2.0 video animation prompt to bring this image to life:

Original scene: {idea}
Image prompt used: {image_prompt}

Requirements:
- Describe gentle, natural motion for Alayna and Whisky (babies and puppies move softly)
- Include subtle environmental motion (dust motes in golden light, soft fabric movement)
- Specify a gentle camera movement (slow push in, slight drift, or hold still)
- Maintain warm golden lighting throughout all 8 seconds
- Format: 9:16 vertical, 8 seconds, smooth cinematic motion, no jarring cuts
- Keep it under 100 words
- Output ONLY the prompt text, nothing else""",
            }
        ],
    )
    return response.content[0].text.strip()


def generate_caption(idea: str, client: anthropic.Anthropic) -> str:
    """Generate an Instagram caption with hashtags."""
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""Write an Instagram caption for this moment between Alayna and Whisky:

Scene: {idea}

Requirements:
- 2-3 lines max of actual caption text (not counting hashtags)
- Tone: mix of heartfelt AND funny — like a loving, witty parent wrote it
- Can be from Alayna's POV, Whisky's POV, or parent's POV — pick the most charming angle
- Include relevant emojis (tasteful, not excessive — 3-5 max)
- End with a blank line then these hashtags on one line:
  #BabyAndDog #GoldenRetriever #BabyLife #AlaynAndWhisky #CuteOverload #BabyAndPuppy #GoldenHour #HeartMelting #PuppyLove #BabyGirl #GoldenRetrieverPuppy #BabyFirsts #FamilyDog #TogetherForever
- Add 3-5 more scene-specific hashtags after the standard ones
- Output ONLY the caption text + hashtags, nothing else""",
            }
        ],
    )
    return response.content[0].text.strip()
