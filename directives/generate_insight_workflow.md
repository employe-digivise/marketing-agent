# Directive: Generate Insight Workflow

## Goal
Create high-quality, data-driven "Insight" articles for Digivise that position the brand as a Trusted Advisor. Articles must be valuable, analytical, and professional—not hard-selling.

## Inputs
1.  **Media URL** (TikTok/Instagram/YouTube) OR **Topic & Keywords**.
2.  **Category** (marketplace, ads-strategy, industry-trends, case-study, data-insights).

## Outputs
A JSON payload sent to the Supabase Webhook with the following structure:
- `title`, `slug`, `excerpt`
- `content` (Intro)
- `featured_image` (Visual 1)
- `content_1` (Body Part 1)
- `image_2` (Visual 2)
- `content_2` (Body Part 2)
- `image_3` (Visual 3)
- `content_3` (Conclusion/CTA)
- `meta_description`, `tags`, `author`, `video_url` (optional)

## Workflow Steps

### 1. Reception & Transcription
- If Input is **URL**:
  - Detect platform (TikTok/IG vs YouTube).
  - use `transcribe_media.py` to get full text.
  - If Video, capture `video_url`.
- If Input is **Topic**:
  - Use as base query.

### 2. Research & Validation
- **Agent**: `execution/research_topic.py`
- **Tool**: Perplexity AI (`sonar-reasoning-pro` or `sonar-pro`).
- **Action**: 
  - Validate claims from transcript (if any).
  - Find latest 2024/2025 statistics relevant to the topic.
  - Find 1-2 real-world examples or benchmarks.

### 3. Content Composition (The "Writer")
- **Agent**: `execution/generate_insight_content.py`
- **Model**: GPT-5 (or gpt-4o).
- **Structure**:
  - **Hook**: Strong opening, addressing a pain point or massive opportunity.
  - **Body**: Deep dive into the "Why" and "How". Use data callouts.
  - **Splitting**: PROACTIVELY split content into 3 logical chunks:
    - `content`: Intro + Hook.
    - `content_1`: The Core Problem/Analysis.
    - `content_2`: The Solution/Strategy.
    - `content_3`: Recap + Soft CTA.
- **Language**: Bahasa Indonesia (Professional, Insightful).

### 4. Visual Generation (The "Artist")
- **Agent**: `execution/generate_insight_images.py`
- **Model**: `fal-ai/nano-banana-pro` (Flux).
- **Style**: "Hyper-realistic, professional photography, cinematic lighting, corporate setting or highly detailed data visualization, 16:9 aspect ratio."
- **Assignments**:
  - `featured_image`: Represents the overall hook.
  - `image_2`: Represents a specific data point or "working" scene.
  - `image_3`: Represents success/growth/result.

### 5. Publishing
- **Agent**: `execution/publish_insight.py`
- **Action**: Post JSON to Webhook.
- **Rules**:
  - `slug` must be unique (append timestamp if needed).
  - Retry on 5xx errors.

## Quality Constraints
- **No Hallucinations**: All stats must come from Research step.
- **No Fluff**: Every paragraph must add value.
- **Brand Voice**: Digivise is an expert partner, not a cheerleader. Avoid excessive exclamations ("!!!") or emojis in the article body.
