# About Explain-It-Back

## Inspiration
I was tired of "study helpers" that just hand over answers. They feel helpful in the moment, but on exam day you realize you never actually understood anything. I wanted the opposite: an AI that refuses to give the answer and makes you do the thinking. The name comes from the idea that if you can explain something back, you actually know it.

## What I learned
- Prompting matters more than model size. Getting a model to *not* answer took more iteration than getting it to answer.
- Streamlit's session state is great for a quick prototype but you have to be careful about reruns wiping things.
- Small guards (like checking for "the answer is") catch a surprising number of leaks.

## How I built it
- Python + Streamlit for the UI, with a provider-agnostic LLM wrapper so I can swap Groq, Gemini, or any OpenAI-compatible API by changing one env var.
- A Socratic system prompt that forces one question at a time and classifies understanding as solid / partial / misconception.
- A separate prompt produces a structured JSON gap report at the end.
- Sessions saved as local JSON files; optional PDF/notes grounding with pypdf.

## Challenges
- The model kept wanting to be "helpful" and sneak in answers. I added a leak filter and lowered temperature.
- Free-tier rate limits and slow responses meant I had to keep prompts short.
- Keeping the dialogue state consistent across Streamlit reruns took some debugging.
