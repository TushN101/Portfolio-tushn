"""Single source of truth for blog topics and post metadata."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Topic:
    """Topic category metadata used across navigation, filtering, and post badges."""

    slug: str
    label: str
    description: str


@dataclass(frozen=True)
class Post:
    """Metadata for a single technical writeup rendered from templates/posts/post{id}.html."""

    id: int
    title: str
    summary: str
    published: date
    tag: str
    category: str
    read_time: str
    image: str = ""
    featured: bool = False
    toc: tuple[tuple[str, str], ...] = ()

    @property
    def date_iso(self) -> str:
        return self.published.isoformat()

    @property
    def date_display(self) -> str:
        return f"{self.published.strftime('%B')} {self.published.day}, {self.published.year}"


TOPICS: dict[str, Topic] = {
    "api": Topic(
        slug="api",
        label="Web & APIs",
        description="API access control, authentication flaws, and web application security.",
    ),
    "disclosure": Topic(
        slug="disclosure",
        label="Disclosures",
        description="Coordinated vulnerability disclosures and CERT-In reports.",
    ),
    "crypto": Topic(
        slug="crypto",
        label="Cryptography",
        description="Encryption design flaws, key management, and entropy analysis.",
    ),
    "network": Topic(
        slug="network",
        label="Networking",
        description="Wireless access controls, Layer 2 behavior, and network tooling.",
    ),
    "mobile": Topic(
        slug="mobile",
        label="Mobile AppSec",
        description="Static analysis and configuration security in Android applications.",
    ),
    "devops": Topic(
        slug="devops",
        label="Systems & DevOps",
        description="Observability, metrics pipelines, alerting, and Linux infrastructure.",
    ),
}


_RAW_POSTS: tuple[Post, ...] = (
    Post(
        id=8,
        title="Building Full-Stack Observability with Prometheus & Grafana",
        summary=(
            "A practical guide to end-to-end monitoring: instrumenting Python web services, "
            "capturing host telemetry with Node Exporter, debugging Grafana label mismatches, "
            "and configuring Prometheus threshold alert rules."
        ),
        published=date(2026, 11, 22),
        tag="DevOps & Observability",
        category="devops",
        read_time="8 min read",
        image="/static/post8/grafana_flask_dashboard.png",
        featured=True,
        toc=(
            ("architecture", "1. The Core Architecture: Why Prometheus & Grafana?"),
            ("installation", "2. Installation & Environment Setup"),
            ("host-telemetry", "3. Phase 1: Host Telemetry with Node Exporter"),
            ("app-telemetry", "4. Phase 2: Application Telemetry with Flask"),
            ("label-mismatch", "5. Troubleshooting: The \"No Data\" Label Mismatch Trap"),
            ("threshold-alerting", "6. Phase 3: Threshold Alerting with Prometheus Rules"),
            ("summary", "7. Summary & Observability Checklist"),
        ),
    ),
    Post(
        id=7,
        title="Master API Key Exposure: Infrastructure-Wide Compromise",
        summary=(
            "Discovered an exposed super-admin X-API-KEY in client-side requests on qobo.dev, "
            "enabling administrative access to user PII, credentials, order records, and storefront pricing."
        ),
        published=date(2026, 3, 31),
        tag="Broken Authentication",
        category="api",
        read_time="7 min read",
        image="/static/post7/image_with_apikey.png",
        featured=True,
        toc=(
            ("enumeration", "1. Enumeration and Subdomain Discovery"),
            ("intercepting-api-key", "2. Intercepting the Master API Key"),
            ("excessive-privileges", "3. Excessive Privileges and Administrative Endpoint Access"),
            ("proof-of-concept", "4. Proof of Concept: Rate Modification"),
            ("impact", "Conclusion and Impact Assessment"),
            ("remediation", "Responsible Disclosure and Remediation"),
        ),
    ),
    Post(
        id=6,
        title="Encrypted File Sharing Website Vulnerability",
        summary=(
            "Found a key-management flaw where storing hashes of 4-digit access codes in a public "
            "API response allowed full lookup-table recovery and decryption of shared files."
        ),
        published=date(2026, 2, 14),
        tag="Cryptography",
        category="crypto",
        read_time="5 min read",
        image="/static/post6/poc.png",
        featured=True,
    ),
    Post(
        id=1,
        title="Critical Information Disclosure Bug in Government Site",
        summary=(
            "Debug mode left enabled on yukti.mic.gov.in leaked source code snippets, environment "
            "details, Git commit hashes, and system internals on API errors. Reported to CERT-In."
        ),
        published=date(2025, 11, 29),
        tag="CERT-In Disclosure",
        category="disclosure",
        read_time="4 min read",
        image="/static/post1/dashboard_image_1.png",
        featured=True,
    ),
    Post(
        id=2,
        title="College Wi-Fi Security Research: Evaluating MAC-Based Access Controls",
        summary=(
            "An investigation into campus wireless access control mechanisms, examining the "
            "limitations of Layer 2 MAC address filtering with a cross-platform C++ proof of concept."
        ),
        published=date(2025, 11, 24),
        tag="Network Security",
        category="network",
        read_time="6 min read",
        image="/static/post2/tool_action.png",
        featured=False,
        toc=(
            ("network-architecture", "1. Network Architecture and Context"),
            ("access-control-boundaries", "2. Investigating Access Control Boundaries"),
            ("technical-implementation", "3. Technical Implementation & Cross-Platform Automation"),
            ("observations", "4. Observations in Testing"),
            ("remediation", "5. Security Implications and Remediation"),
        ),
    ),
    Post(
        id=4,
        title="Security Assessment of University Mobile App",
        summary=(
            "Static analysis of an educational Android application identified hardcoded JWT signing "
            "secrets, an unauthenticated Firebase database, internal staging IPs, and cleartext HTTP."
        ),
        published=date(2024, 8, 15),
        tag="Mobile AppSec",
        category="mobile",
        read_time="5 min read",
        image="",
        featured=False,
    ),
    Post(
        id=3,
        title="Exposed Corporate Data on File Sharing Platform",
        summary=(
            "Identified unauthenticated PocketBase API endpoints on fs.sujal.xyz, exposing stored "
            "uploads including corporate CI, Git, Slack, and database credentials."
        ),
        published=date(2024, 7, 28),
        tag="API Security",
        category="api",
        read_time="5 min read",
        image="/static/post3/output.png",
        featured=False,
        toc=(
            ("context", "Context & Background"),
            ("vulnerability-analysis", "Vulnerability Analysis"),
            ("impact", "Impact Assessment & Exposed Credentials"),
            ("disclosure", "Responsible Disclosure"),
            ("developer-response", "Response from the Developer"),
            ("resolution", "Resolution and Remediation"),
        ),
    ),
    Post(
        id=5,
        title="Public Directory Exposure on Government Website",
        summary=(
            "Discovered an open /emarketplace/ directory listing on phdcci.in containing a "
            "downloadable WordPress backup archive with plaintext database credentials and salts."
        ),
        published=date(2024, 6, 10),
        tag="CERT-In Disclosure",
        category="disclosure",
        read_time="4 min read",
        image="/static/post5/directory_listing.png",
        featured=False,
    ),
)

# Canonical chronological ordering (newest first)
POSTS: tuple[Post, ...] = tuple(
    sorted(_RAW_POSTS, key=lambda p: (p.published, p.id), reverse=True)
)

POSTS_BY_ID: dict[int, Post] = {post.id: post for post in POSTS}


def get_post(post_id: int) -> Optional[Post]:
    """Return a Post by numeric ID, or None if not registered."""
    return POSTS_BY_ID.get(post_id)


def get_adjacent_posts(post_id: int) -> tuple[Optional[Post], Optional[Post]]:
    """Return (newer_post, older_post) adjacent to post_id in chronological order."""
    for index, post in enumerate(POSTS):
        if post.id == post_id:
            newer = POSTS[index - 1] if index > 0 else None
            older = POSTS[index + 1] if index + 1 < len(POSTS) else None
            return newer, older
    return None, None


def filter_posts(topic_slug: Optional[str] = None) -> tuple[Post, ...]:
    """Filter POSTS by topic slug if valid; return all posts when slug is empty."""
    if not topic_slug or topic_slug == "all":
        return POSTS
    return tuple(post for post in POSTS if post.category == topic_slug)


def group_posts_by_year(posts: tuple[Post, ...]) -> list[tuple[int, list[Post]]]:
    """Group chronologically sorted posts into [(year, [Post, ...]), ...] pairs."""
    groups: list[tuple[int, list[Post]]] = []
    for post in posts:
        year = post.published.year
        if not groups or groups[-1][0] != year:
            groups.append((year, [post]))
        else:
            groups[-1][1].append(post)
    return groups


def get_topic_counts() -> list[tuple[Topic, int]]:
    """Return all configured topics paired with their post counts."""
    counts = {slug: 0 for slug in TOPICS}
    for post in POSTS:
        if post.category in counts:
            counts[post.category] += 1
    return [(TOPICS[slug], counts[slug]) for slug in TOPICS]
