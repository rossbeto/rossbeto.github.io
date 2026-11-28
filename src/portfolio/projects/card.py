"""The portfolio card contract and the synced project page. Pure: Markdown in, Markdown out.

A card (`docs/portfolio-card.md` in a project repo, or `data/projects/<slug>/portfolio-card.md`
here) has exactly these `##` sections, in any order: Title, Pitch, Media, Highlights, Tech stack,
Links. Links are rewritten for the site: relative links point at the file on GitHub (the pinned
commit, or a local card's branch); images must be listed in the source's `media` and point at
their copy under `docs/assets/projects/<slug>/`.
"""

import json
import posixpath
import re
from dataclasses import dataclass

from portfolio.projects.model import Kind, ProjectSource

SECTIONS = ("Title", "Pitch", "Media", "Highlights", "Tech stack", "Links")
_HEADING = re.compile(r"^## +(.+?) *$", re.MULTILINE)
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_LINK = re.compile(r"(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)\)")
_SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.IGNORECASE)
_IMAGE_ITEM = re.compile(r"^- +(!\[[^\]]*\]\([^)\s]+\)) *$")

LAB_NOTE = (
    '!!! info "A personal lab"\n'
    "    I built this on my own time to work through problems I find interesting. Numbers on\n"
    "    this page are test numbers, not production traffic.\n"
)


class CardError(ValueError):
    """The card breaks the contract; the message names the card and the problem."""


@dataclass(frozen=True)
class Card:
    title: str
    pitch: str
    media: str
    highlights: str
    tech: str
    links: str


def parse_card(text: str, name: str) -> Card:
    body = _COMMENT.sub("", text)
    parts = _HEADING.split(body)  # [before, heading, content, heading, content, ...]
    found: dict[str, str] = {}
    for heading, content in zip(parts[1::2], parts[2::2], strict=True):
        if heading not in SECTIONS:
            raise CardError(f"{name}: unknown section '## {heading}' (expected {SECTIONS})")
        if heading in found:
            raise CardError(f"{name}: section '## {heading}' appears twice")
        found[heading] = content.strip()
    missing = [s for s in SECTIONS if s not in found]
    if missing:
        raise CardError(f"{name}: missing section(s): {', '.join('## ' + s for s in missing)}")
    empty = [s for s in SECTIONS if not found[s]]
    if empty:
        raise CardError(f"{name}: empty section(s): {', '.join('## ' + s for s in empty)}")
    if "\n" in found["Title"]:
        raise CardError(f"{name}: '## Title' must be one line")
    return Card(
        title=found["Title"],
        pitch=found["Pitch"],
        media=found["Media"],
        highlights=found["Highlights"],
        tech=found["Tech stack"],
        links=found["Links"],
    )


def rewrite_links(markdown: str, source: ProjectSource) -> str:
    """Relative file links → the file on GitHub; images → the copied asset.

    A repo source links at its pinned commit; a local source at its branch, and only when its
    repo is public (a private repo's card may not link into the repo at all).
    """
    card_dir = posixpath.dirname(source.card)
    page_dir = posixpath.dirname(source.page)

    def replace(match: re.Match[str]) -> str:
        bang, text, target = match.groups()
        if _SCHEME.match(target) or target.startswith("#"):
            if bang:
                raise CardError(
                    f"{source.origin}: image {target!r} must be a card file (no hotlinks)"
                )
            return match.group(0)
        path, _, fragment = target.partition("#")
        if bang:
            resolved = posixpath.normpath(posixpath.join(card_dir, path))
            if resolved not in source.media:
                raise CardError(f"{source.origin}: image {resolved!r} is not listed in `media`")
            return f"![{text}]({posixpath.relpath(source.asset(resolved), page_dir)})"
        url = source.link_url(path)
        if url is None:
            why = (
                "points outside the repository"
                if source.public
                else ("points into a private repository: use a public URL or plain text")
            )
            raise CardError(f"{source.origin}: link {target!r} {why}")
        return f"[{text}]({url}{'#' + fragment if fragment else ''})"

    out = _LINK.sub(replace, markdown)
    if not source.public and source.repo_url in out:
        raise CardError(f"{source.origin}: mentions the private repository {source.repo_url}")
    return out


def _media_block(media: str) -> str:
    """Image bullets become full-width images; the other bullets stay a list under them."""
    images, rest = [], []
    for line in media.splitlines():
        m = _IMAGE_ITEM.match(line)
        if m:
            images.append(m.group(1) + "{ loading=lazy }")
        elif line.strip():
            rest.append(line)
    return "\n\n".join([*images, "\n".join(rest)] if rest else images)


def _scalar(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)  # JSON scalars and lists are valid YAML


def render_synced_page(card: Card, source: ProjectSource) -> str:
    m = source.meta
    fields: dict[str, object] = {
        "title": card.title,
        "summary": m.summary,
        "description": m.summary,
        "stage": m.stage.value,
        "kind": m.kind.value,
        "repo": source.repo_url,
        "repo_public": source.public,
        **({"image": m.image, "image_alt": m.image_alt} if m.image else {}),
        "tags": m.tags,
        "featured": m.featured,
        "order": m.order,
    }
    front = "\n".join(f"{k}: {_scalar(v)}" for k, v in fields.items())
    sections = [
        f"---\n{front}\n---",
        f"<!-- Generated by `portfolio sync-projects` from {source.origin}: "
        "edit the card there, then sync. -->",
        f"# {card.title}",
        *([LAB_NOTE.rstrip()] if m.kind is Kind.LAB else []),
        rewrite_links(card.pitch, source),
        _media_block(rewrite_links(card.media, source)),
        "## Highlights\n\n" + rewrite_links(card.highlights, source),
        "## Tech stack\n\n" + rewrite_links(card.tech, source),
        "## Links\n\n" + rewrite_links(card.links, source),
    ]
    return "\n\n".join(sections) + "\n"
