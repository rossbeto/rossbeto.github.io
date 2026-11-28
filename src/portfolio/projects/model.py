"""Project front matter (`docs/projects/<slug>.md`). Pure, no I/O."""

import posixpath
import re
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Discriminator,
    Field,
    Tag,
    model_validator,
)

from portfolio.model import no_placeholder

Text = Annotated[str, AfterValidator(no_placeholder)]


class Stage(StrEnum):
    ACTIVE = "active"
    DONE = "done"
    ARCHIVED = "archived"


class Kind(StrEnum):
    LAB = "lab"
    WORK_PUBLIC = "work-public"
    OSS = "oss"


KIND_LABEL = {Kind.LAB: "Personal lab", Kind.WORK_PUBLIC: "Work (public)", Kind.OSS: "Open source"}


def _asset(value: str) -> str:
    if not value.startswith("assets/") or ".." in value:
        raise ValueError(f"expected a path under docs/assets/, got {value!r}")
    return value


class ProjectMeta(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    title: Annotated[Text, Field(min_length=1, max_length=60)]
    summary: Annotated[Text, Field(min_length=1, max_length=160)]
    # Search results and share previews; Material's own key. Defaults to the site description.
    description: Annotated[Text | None, Field(max_length=160)] = None
    stage: Stage
    kind: Kind
    repo: Annotated[str, Field(pattern=r"^https://github\.com/[\w.-]+/[\w.-]+$")]
    # False until the repository is public: the site then never links to it (tested).
    repo_public: bool = False
    image: Annotated[str | None, AfterValidator(lambda v: v and _asset(v))] = None
    image_alt: Text | None = None
    tags: Annotated[list[str], Field(min_length=1, max_length=8)]
    featured: bool = False
    order: int = 100
    hide: list[str] = []  # Material's own front-matter key (e.g. [toc])

    @model_validator(mode="after")
    def _image_needs_alt(self) -> Self:
        if self.image and not self.image_alt:
            raise ValueError("image_alt is required when image is set")
        return self


class Project(BaseModel):
    model_config = ConfigDict(frozen=True)

    src: str  # relative to docs/, e.g. "projects/tenantlab.md"
    meta: ProjectMeta


# Synced projects (Phase 006): data/projects.yml lists the projects whose portfolio card becomes
# the project page. Two modes:
#   repo  (default) the card and media are read from a public GitHub repo, pinned to a commit;
#   local the card and media are files in data/projects/<slug>/ (any repo, public or private,
#         no network): copy the card there and edit it in this repo.

SHA = r"^[0-9a-f]{40}$"
REPO = r"^[\w.-]+/[\w.-]+$"
LOCAL_DIR = "data/projects"  # local cards: data/projects/<slug>/<card>, relative to the root


def _repo_path(value: str) -> str:
    """A file inside the repo (or the local folder): relative, no `..`, plain characters."""
    if not re.fullmatch(r"[\w./-]+", value) or value.startswith("/") or ".." in value:
        raise ValueError(f"expected a relative file path without '..', got {value!r}")
    return value


RepoPath = Annotated[str, AfterValidator(_repo_path)]


class SourceMeta(BaseModel):
    """Site-only fields that the card does not carry (the card holds title and text)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    summary: Annotated[Text, Field(min_length=1, max_length=160)]
    stage: Stage
    kind: Kind
    image: Annotated[str | None, AfterValidator(lambda v: v and _asset(v))] = None
    image_alt: Text | None = None
    tags: Annotated[list[str], Field(min_length=1, max_length=8)]
    featured: bool = False
    order: int = 100


class _Source(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    slug: Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]*$")]
    repo: Annotated[str, Field(pattern=REPO)]  # owner/name on GitHub
    card: RepoPath
    media: list[RepoPath] = []  # paths in the same tree as `card` (repo, or the local folder)
    meta: SourceMeta

    @model_validator(mode="after")
    def _media_names_are_unique(self) -> Self:
        names = [m.rsplit("/", 1)[-1] for m in self.media]
        if len(set(names)) != len(names):
            raise ValueError(f"two media files share a file name: {self.media}")
        return self

    @property
    def page(self) -> str:
        """The generated page, relative to docs/."""
        return f"projects/{self.slug}.md"

    def asset(self, media_path: str) -> str:
        """Where a media file is copied, relative to docs/."""
        return f"assets/projects/{self.slug}/{media_path.rsplit('/', 1)[-1]}"

    @property
    def repo_url(self) -> str:
        return f"https://github.com/{self.repo}"


class RepoSource(_Source):
    """The card lives in a public repo and is read at a pinned commit."""

    mode: Literal["repo"] = "repo"
    ref: Annotated[str, Field(pattern=SHA)]  # a full commit SHA: reproducible and reviewed
    card: RepoPath = "docs/portfolio-card.md"

    @property
    def public(self) -> bool:
        return True  # sync reads public repos only

    @property
    def origin(self) -> str:
        return f"{self.repo}@{self.ref[:12]} ({self.card})"

    def link_url(self, path: str) -> str | None:
        """A file link relative to the card → the file on GitHub at the pinned commit."""
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(self.card), path))
        if resolved.startswith(".."):
            return None
        return f"{self.repo_url}/blob/{self.ref}/{resolved}"


class LocalSource(_Source):
    """The card and media are files in data/projects/<slug>/, edited in this repo."""

    mode: Literal["local"]
    card: RepoPath = "portfolio-card.md"
    repo_public: bool = False  # private: the page never links to the repo (tested)
    # Only for a public repo: relative links in the card point at `branch`, resolved from
    # `repo_dir`, the folder the card sits in inside the repo.
    branch: Annotated[str, Field(pattern=r"^[\w./-]+$")] = "main"
    repo_dir: RepoPath = "docs"

    @property
    def public(self) -> bool:
        return self.repo_public

    @property
    def folder(self) -> str:
        """The card's folder, relative to the project root."""
        return f"{LOCAL_DIR}/{self.slug}"

    @property
    def origin(self) -> str:
        return f"{self.folder}/{self.card}"

    def link_url(self, path: str) -> str | None:
        """A file link relative to the card → the repo file on `branch`; None if private."""
        if not self.repo_public:
            return None
        resolved = posixpath.normpath(posixpath.join(self.repo_dir, path))
        if resolved.startswith(".."):
            return None
        return f"{self.repo_url}/blob/{self.branch}/{resolved}"


def _mode(value: object) -> str:
    if isinstance(value, dict):
        return str(value.get("mode", "repo"))
    return str(getattr(value, "mode", "repo"))


ProjectSource = Annotated[
    Annotated[RepoSource, Tag("repo")] | Annotated[LocalSource, Tag("local")],
    Discriminator(_mode),
]
