
import pytest

from backend.app.services.url_analyzer import analyze_url


def get_categories(result):
    return [finding["category"] for finding in result["findings"]]


def test_private_ipv4_is_blocked():
    result = analyze_url("http://192.168.1.1/login")
    assert result["status"] == "flag"
    assert "private_or_local_address" in get_categories(result)


def test_ipv6_loopback_is_blocked():
    result = analyze_url("http://[::1]/")
    assert result["status"] == "flag"
    assert "private_or_local_address" in get_categories(result)


def test_localhost_is_blocked():
    result = analyze_url("http://localhost/")
    assert result["status"] == "flag"
    assert "private_or_local_address" in get_categories(result)


def test_link_local_ipv4_is_blocked():
    result = analyze_url("http://169.254.169.254/")
    assert result["status"] == "flag"
    assert "private_or_local_address" in get_categories(result)


def test_public_ip_is_flagged():
    result = analyze_url("http://8.8.8.8/login")
    assert "ip_address_url" in get_categories(result)


def test_url_shortener_is_detected():
    result = analyze_url("https://bit.ly/example123")
    assert "url_shortener" in get_categories(result)


def test_punycode_domain_is_detected():
    result = analyze_url("https://xn--pple-43d.com")
    assert "punycode_domain" in get_categories(result)


def test_unsupported_scheme_is_rejected():
    result = analyze_url("ftp://example.com/file")
    assert result["status"] == "unavailable"
    assert result["checks"][0]["status"] == "flag"


def test_embedded_credentials_are_detected():
    result = analyze_url("https://user:password@example.com/login")
    assert "embedded_credentials" in get_categories(result)


def test_http_warning_is_detected():
    result = analyze_url("http://example.com")
    assert "insecure_http" in get_categories(result)


def test_dns_failure_returns_unknown(monkeypatch):
    import socket

    def fake_getaddrinfo(*args, **kwargs):
        raise socket.gaierror("DNS lookup failed")

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)

    result = analyze_url("https://example.com")

    dns_check = next(
        check for check in result["checks"]
        if check["name"] == "dns_safety"
    )

    assert dns_check["status"] == "unknown"


def test_dns_resolving_to_private_ip_is_blocked(monkeypatch):
    import socket

    def fake_getaddrinfo(*args, **kwargs):
        return [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("192.168.1.10", 0)
            )
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)

    result = analyze_url("https://example.com")

    assert result["status"] == "flag"
    assert "unsafe_dns_resolution" in get_categories(result)


def test_https_public_domain_has_no_http_warning(monkeypatch):
    import socket

    def fake_getaddrinfo(*args, **kwargs):
        return [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("8.8.8.8", 0)
            )
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)

    result = analyze_url("https://example.com")

    assert "insecure_http" not in get_categories(result)
    assert result["status"] == "unknown"
