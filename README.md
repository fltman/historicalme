# HistoricalMe

[![Support me on Patreon](https://img.shields.io/badge/Patreon-Support%20my%20work-FF424D?style=flat&logo=patreon&logoColor=white)](https://www.patreon.com/AndersBjarby)

Drop in a reference photo of a person and get back a set of photorealistic images that place them into famous and unexpected historical moments. Claude Sonnet writes 10 diverse, period-accurate prompts from the photo, then Gemini generates a close-up image for each — all through OpenRouter.

## What it does

- Encodes your reference photo and sends it to `anthropic/claude-sonnet-4` to generate 10 historical scene prompts as JSON
- Saves the prompt set to `historical_prompts.json`
- Generates one image per prompt with `google/gemini-2.5-flash-image-preview` and saves each as a PNG
- Covers a wide range of eras and event types (discoveries, expeditions, cultural moments, scientific milestones)

## Setup

```bash
pip install openai python-dotenv
echo "OPENROUTER_API_KEY=sk-or-..." > .env
```

## Usage

```bash
python historical_image_generator.py path/to/photo.jpg
```

## Tech

Python, OpenRouter (Claude Sonnet for prompts, Gemini for image generation).
