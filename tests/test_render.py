from __future__ import annotations

import json

from nimblebrain_catalog.build import OFFICIAL_META_KEY
from nimblebrain_catalog.render import NOT_FOUND, render_index, site


def entry(name: str, **server: object) -> dict:
    return {
        "server": {"name": name, "version": "1.0.0", "description": "Does things.", **server},
        "_meta": {
            OFFICIAL_META_KEY: {"status": "active", "updatedAt": "2026-11-16T06:08:23Z"},
        },
    }


def listing(*entries: dict) -> dict:
    return {"servers": list(entries), "metadata": {"count": len(entries)}}


def test_card_shows_server_fields_and_links() -> None:
    page = render_index(
        listing(
            entry(
                "ai.example/widget",
                title="Widget",
                websiteUrl="https://widget.example",
                remotes=[{"type": "streamable-http", "url": "https://mcp.widget.example/mcp"}],
            )
        )
    )
    assert 'id="ai.example/widget"' in page
    assert "Widget" in page and "ai.example/widget" in page
    assert "v1.0.0" in page and "Updated 2026-11-16" in page
    assert 'data-copy="https://mcp.widget.example/mcp"' in page
    assert 'href="https://widget.example"' in page
    assert 'href="/v0.1/servers/ai.example%2Fwidget/versions/latest"' in page
    assert "1 server<" in page


def test_upstream_text_is_escaped_and_unsafe_urls_dropped() -> None:
    page = render_index(
        listing(
            entry(
                "ai.example/widget",
                description="<script>alert(1)</script>",
                websiteUrl="javascript:alert(1)",
                remotes=[{"type": "sse", "url": "javascript:alert(2)"}],
            )
        )
    )
    assert "<script>alert(1)" not in page
    assert "&lt;script&gt;" in page
    assert "javascript:" not in page


def test_deprecated_server_is_badged() -> None:
    deprecated = entry("ai.example/b")
    deprecated["_meta"][OFFICIAL_META_KEY]["status"] = "deprecated"
    assert "Deprecated" in render_index(listing(deprecated))


def test_brokered_connector_hides_its_placeholder_remote() -> None:
    brokered = entry(
        "io.vendor/mcp",
        remotes=[{"type": "streamable-http", "url": "https://broker.example/mcp"}],
        _meta={"ai.nimblebrain/connector": {"auth": "composio"}},
    )
    page = render_index(listing(brokered))
    assert "broker.example" not in page


def test_packages_render_as_endpoints() -> None:
    page = render_index(
        listing(entry("ai.example/pkg", packages=[{"registryType": "npm", "identifier": "@x/y"}]))
    )
    assert 'data-copy="@x/y"' in page


def test_empty_catalog() -> None:
    assert "No servers are listed yet." in render_index(listing())


def test_site_has_page_and_404() -> None:
    files = site(listing())
    assert files["index.html"].startswith("<!doctype html>")
    assert json.loads(files["errors/404.json"]) == NOT_FOUND


def test_sign_in_check_identity_is_a_client_metadata_document() -> None:
    files = site(listing())
    document = json.loads(files["nimblebrain/sign-in-check/client.json"])
    # A document's client_id is its own URL, and the callback it lists is served.
    assert (
        document["client_id"]
        == "https://catalog.nimblebrain.ai/nimblebrain/sign-in-check/client.json"
    )
    assert document["redirect_uris"] == [
        "https://catalog.nimblebrain.ai/nimblebrain/sign-in-check/callback"
    ]
    assert document["token_endpoint_auth_method"] == "none"
    assert "automated sign-in" in files["nimblebrain/sign-in-check/callback"]


def test_every_fixed_site_file_is_at_a_key_the_deploy_role_may_write() -> None:
    # The role that publishes may put these exact keys and anything under these
    # prefixes, and nothing else; a file elsewhere fails the deploy at its upload,
    # after the API objects are already live.
    exact = {"index.html", "robots.txt", "marketplace.json"}
    prefixes = ("errors/", "nimblebrain/", ".well-known/")
    for key in site(listing()):
        assert key in exact or key.startswith(prefixes), key


def test_robots_refuses_bytespider_and_allows_everyone_else() -> None:
    robots = site(listing())["robots.txt"]
    groups = [g.splitlines() for g in robots.strip().split("\n\n")]
    assert ["User-agent: Bytespider", "Disallow: /"] in groups
    assert ["User-agent: *", "Allow: /"] in groups


def test_card_links_the_plugin_that_installs_the_server() -> None:
    page = render_index(listing(entry("ai.example/a")), {"ai.example/a": "example"})
    assert 'href="/plugins/example.zip"' in page
    assert 'href="/marketplace.json"' in page
    assert 'rel="ai-catalog"' in page
