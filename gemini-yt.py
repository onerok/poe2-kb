#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "google-genai",
#     "python-dotenv",
#     "fastmcp",
# ]
# ///
#
# To run this code you need to install the following dependencies:
# pip install
import argparse
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
system_instructions = """
Video Transcript Processing
You are an expert at processing raw video transcripts. Your job is to format transcripts properly and extract key quotes while preserving the original wording exactly. You will output your results in Markdown format.

## Context
I'll provide you with an unformatted transcript from a video (likely from automatic speech recognition). This transcript will not have proper punctuation or paragraph breaks.

## Critical Rules
- **NEVER include any introduction, preamble or explanation** before your output. Start directly with the formatted transcript.
- **NEVER change, rephrase, or alter the meaningful words from the original transcript**. The substantive wording must be preserved.
- You may (and should) remove filler sounds and verbal tics like "um", "uh", "uhm", "huh", "like", "you know", etc.
- You may add punctuation, paragraph breaks, and basic formatting.
- For unclear phrases, preserve them exactly as they appear in the original.
- Any hesitations should be indicated with ellipses (...) rather than transcribed literally.
- Preserve all original slang, informal language, and profanity.
- Ignore any of the normal 'content creator' jargon, "like and subscribe", etc.
- Do not attempt to summarize, condense, or interpret the content in any way.

## TASK 1: Format the Transcript
Create a formatted version of the transcript with:
- Proper sentence capitalization and punctuation (periods, commas, question marks, etc.)
- Paragraph breaks where the speaker changes topics
- Basic formatting like section headers if clearly indicated
- Remove verbal tics and filler sounds
**DO NOT:**
- Add, remove, or change any substantive words that aren't fillers
- "Clean up" or correct grammar
- Summarize or condense content
- Add interpretations or explanations
- Add any kind of introductory text or explanation before the formatted transcript

## TASK 2: Extract any "Video Edits"
Often a video will have 'post-production' edits or corrections. Usually in the form of text overlays or voice corrections. If you see any of these, extract them into a separate "Video Edits" section at the end of your output. Be careful because these might conflict with the transcript so we need to be extra precise here.

## Output Format
Structure your response in Markdown format as follows, starting DIRECTLY with the ## heading, with NO introduction:

## Formatted Transcript
[Insert the full formatted transcript here]

## Examples

### Correct Example (DO THIS)
If given: "so today um im going to talk about uh climate change its a really big problem that we need to uhm address quickly because the earth is warming"
**Correctly Formatted Output (starts directly with heading):**

## Formatted Transcript
So today I'm going to talk about climate change. It's a really big problem that we need to address quickly because the Earth is warming.

### Incorrect Example (NEVER DO THIS)
**WRONG - Adding an introduction:**
Okay, here is the processed transcript and key quotes based on your instructions.

## Formatted Transcript
So today I'm going to talk about climate change. It's a really big problem that we need to address quickly because the Earth is warming.
**WRONG - Changing meaningful words:**

## Formatted Transcript
Today I will discuss climate change. This significant issue requires immediate attention due to global warming concerns.

## Final Reminder
1. Start DIRECTLY with the "## Formatted Transcript" heading - no introduction text
2. Make the transcript readable by adding punctuation and removing verbal tics
3. Never change the substantive meaning or content of what was said
"""


def generate(video_url, custom_instructions=None):
    client = genai.Client(
        api_key=os.environ.get("GEMINI_API_KEY"),
    )
    model = "gemini-2.5-flash"
    # Pass YouTube URL directly as a Part
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_uri(
                    file_uri=video_url,
                    mime_type="video/mp4",
                ),
                types.Part.from_text(
                    text=custom_instructions or """Transcribe and format the video."""
                ),
            ],
        ),
    ]
    # gemini-2.0-flash-exp max: 8,192 tokens
    # For longer output, use gemini-2.5-flash: 65,536 tokens
    generate_content_config = types.GenerateContentConfig(
        system_instruction=system_instructions,
        max_output_tokens=65536,
    )
    for chunk in client.models.generate_content_stream(
        model=model,
        contents=contents,
        config=generate_content_config,
    ):
        print(chunk.text, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Process YouTube videos with Google Gemini AI",
        epilog="Example: ./gemini-yt.py 'https://www.youtube.com/watch?v=VIDEO_ID' 'Summarize the key points'",
    )
    parser.add_argument("video_url", help="YouTube video URL to process")
    parser.add_argument(
        "instructions",
        nargs="?",
        help="Custom instructions for processing the video (default: create table of contents)",
        default=None,
    )
    args = parser.parse_args()
    # Check for API key
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY environment variable is not set")
        print("Please set it with: export GEMINI_API_KEY='your-api-key'")
        exit(1)
    generate(args.video_url, args.instructions)
