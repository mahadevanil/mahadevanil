import pytest

from profilekit import readme
from profilekit.github import wait_seconds
from profilekit.sections import Image


def img(**kw):
    return Image(name=kw.pop("name", "stats"), alt=kw.pop("alt", "Stats"),
                 draw=lambda s, t: "", **kw)


def test_picture_sources_are_ordered_narrow_mid_wide():
    html = readme.picture(img())
    srcs = [line.split('srcset="')[1].split('"')[0] for line in html.splitlines() if "srcset" in line]
    assert srcs == ["assets/stats-narrow-dark.svg", "assets/stats-narrow-light.svg",
                    "assets/stats-mid-dark.svg", "assets/stats-mid-light.svg",
                    "assets/stats-wide-dark.svg"]
    assert '<img src="assets/stats-wide-light.svg" alt="Stats" width="100%">' in html


def test_alt_text_is_escaped():
    assert 'alt="A &quot;b&quot; &amp; c"' in readme.picture(img(alt='A "b" & c'))


def test_linked_picture_has_no_inner_whitespace():
    html = readme.picture(img(href="https://example.com", full_width=False))
    assert html.startswith('<a href="https://example.com"><picture>')
    assert "\n" not in html and "> <" not in html


def test_fill_rejects_unknown_placeholder():
    with pytest.raises(KeyError):
        readme.fill("{{ nope }}", {})


def test_fill_replaces_placeholders():
    out = readme.fill("A\n{{ stats }}\nB", {"stats": [img()]})
    assert out.startswith(readme.NOTICE) and "<picture>" in out and "{{" not in out


# --- rate limits ------------------------------------------------------------

def test_wait_honours_retry_after():
    assert wait_seconds(429, {"Retry-After": "30"}, 0, now=0) == 30


def test_wait_until_rate_limit_resets():
    h = {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1100"}
    assert wait_seconds(403, h, 0, now=1000) == 101


def test_plain_403_is_not_retried():
    assert wait_seconds(403, {"X-RateLimit-Remaining": "4000"}, 0, now=0) is None


def test_server_errors_back_off_exponentially():
    assert [wait_seconds(502, {}, a, now=0) for a in range(4)] == [1, 2, 4, 8]


def test_not_found_is_not_retried():
    assert wait_seconds(404, {}, 0, now=0) is None
