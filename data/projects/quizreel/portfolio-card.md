# Portfolio card: quizreel

<!-- Local card (data/projects.yml, mode: local). -->

## Title
quizreel: a studio for multilingual quiz videos

## Pitch
A studio that turns a question bank into quiz videos (16:9 and 9:16) in English, Vietnamese and Chinese, for YouTube.
- A question bank with search in all three languages (Vietnamese accents optional).
- A question editor with a live preview per language, aspect and theme, with layout and font warnings.
- A job system with general and render workers; the first full video is produced end to end.
- Status: phase 006 done (the content side of the studio); publishing comes in later phases.

## Media
- `just up`: the prod-like stack in containers, on a local port.
- `just cli job submit system.ping --param count=20 --follow`: a job fanned out over the workers.
- `just test-multinode`: 3 general and 2 render workers; kill, cancel and drain while jobs run.
- `just e2e`: browser checks against the running stack.

## Highlights
**What is built**
- Login with one-time passwords and lockout, user management.
- Translations, an image annotator, an asset library, collections, import/export including CSV.
- Edit history and conflict detection on questions.

**Lessons**
- Rendering is its own worker class, so heavy video jobs don't starve the rest.
- Testing the multi-node behaviour (kill, drain) early makes the job system trustworthy.

## Tech stack
Python · Django 6 · django-ninja · Pydantic · PostgreSQL · TypeScript · Vite · FFmpeg · Docker Compose · just · mise · pytest · Vitest

## Links
- Repository: private for now; a walkthrough is available on request.
