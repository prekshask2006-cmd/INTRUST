
import socket
import ipaddress
import re
from urllib.parse import urlparse
from typing import Optional


URL_SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "cutt.ly",
    "shorturl.at",
    "rebrand.ly",
    "ow.ly",
    "buff.ly"
}


def is_ip_address(hostname: str) -> bool:
    """Check whether a hostname is an IPv4 or IPv6 address."""
    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        return False


def is_private_or_local_ip(hostname: str) -> bool:
    """Reject non-public IP addresses."""
    try:
        address = ipaddress.ip_address(hostname)
        return not address.is_global
    except ValueError:
        return False


def check_dns_safety(hostname: str) -> dict:
    """
    Resolve a hostname and reject private or non-public IP addresses.
    Does not connect to the website.
    """

    if is_ip_address(hostname):
        if is_private_or_local_ip(hostname):
            return {
                "status": "flag",
                "details": "Private or non-public IP address blocked."
            }

        return {
            "status": "pass",
            "details": "Public IP address detected."
        }

    try:
        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        resolved_ips = list({
            result[4][0] for result in addresses
        })

        if not resolved_ips:
            return {
                "status": "unknown",
                "details": "No DNS addresses were returned."
            }

        for ip in resolved_ips:
            if is_private_or_local_ip(ip):
                return {
                    "status": "flag",
                    "details": (
                        "DNS resolved to a private or non-public IP address."
                    )
                }

        return {
            "status": "pass",
            "details": "DNS resolved only to public IP addresses."
        }

    except (socket.gaierror, OSError):
        return {
            "status": "unknown",
            "details": "DNS resolution failed or was unavailable."
        }


def analyze_url(
    url: str,
    claimed_company: Optional[str] = None
) -> dict:
    """Perform static URL checks and DNS safety inspection."""

    if not isinstance(url, str) or not url.strip():
        return {
            "status": "unavailable",
            "analysis_type": "url",
            "summary": "No URL was provided.",
            "findings": [],
            "checks": []
        }

    url = url.strip()

    findings = []
    checks = []

    def add_check(name: str, status: str, details: str):
        checks.append({
            "name": name,
            "status": status,
            "details": details
        })

    def add_finding(
        category: str,
        severity: str,
        evidence: str,
        explanation: str
    ):
        findings.append({
            "category": category,
            "severity": severity,
            "evidence": evidence,
            "explanation": explanation,
            "confidence": "rule_based"
        })

    # 1. Validate URL.
    try:
        parsed = urlparse(url)

        if parsed.scheme.lower() not in {"http", "https"}:
            raise ValueError("Unsupported URL scheme")

        hostname = parsed.hostname

        if not hostname:
            raise ValueError("Missing hostname")

        _ = parsed.port

        if "%" in hostname:
            raise ValueError("Encoded hostname is not supported")

    except ValueError:
        return {
            "status": "unavailable",
            "analysis_type": "url",
            "summary": "The submitted URL is malformed or unsupported.",
            "findings": [],
            "checks": [{
                "name": "url_format",
                "status": "flag",
                "details": "URL validation failed."
            }]
        }

    hostname = hostname.lower().rstrip(".")

    # Reject local hostnames.
    if hostname == "localhost" or hostname.endswith(".localhost"):
        add_finding(
            "private_or_local_address",
            "critical",
            hostname,
            "Localhost destinations are not allowed."
        )

        add_check(
            "ip_address",
            "flag",
            "Localhost destination blocked."
        )

    add_check(
        "url_format",
        "pass",
        "Supported HTTP/HTTPS URL format detected."
    )

    # 2. Embedded credentials.
    if parsed.username is not None or parsed.password is not None:
        add_finding(
            "embedded_credentials",
            "high",
            hostname,
            "The URL contains embedded username or password information."
        )

        add_check(
            "embedded_credentials",
            "flag",
            "Embedded credentials detected."
        )
    else:
        add_check(
            "embedded_credentials",
            "pass",
            "No embedded credentials detected."
        )

    # 3. IP address checks.
    if is_ip_address(hostname):
        if is_private_or_local_ip(hostname):
            if not any(
                f["category"] == "private_or_local_address"
                for f in findings
            ):
                add_finding(
                    "private_or_local_address",
                    "critical",
                    hostname,
                    "Private, loopback, link-local or reserved IP addresses are blocked."
                )

            add_check(
                "ip_address",
                "flag",
                "Non-public IP address blocked."
            )
        else:
            add_finding(
                "ip_address_url",
                "medium",
                hostname,
                "The URL uses a public IP address instead of a domain name."
            )

            add_check(
                "ip_address",
                "flag",
                "Public IP address used as hostname."
            )
    else:
        add_check(
            "ip_address",
            "pass",
            "Hostname is a domain name."
        )

    # 4. URL shorteners.
    if hostname in URL_SHORTENERS:
        add_finding(
            "url_shortener",
            "medium",
            hostname,
            "URL shorteners hide the final destination."
        )

        add_check(
            "url_shortener",
            "flag",
            "Known URL shortener detected."
        )
    else:
        add_check(
            "url_shortener",
            "pass",
            "No known URL shortener detected."
        )

    # 5. Punycode.
    if "xn--" in hostname:
        add_finding(
            "punycode_domain",
            "high",
            hostname,
            "Punycode detected. Check for possible lookalike characters."
        )

        add_check(
            "punycode",
            "flag",
            "Punycode detected."
        )
    else:
        add_check(
            "punycode",
            "pass",
            "No punycode detected."
        )

    # 6. Excessive subdomains.
    if not is_ip_address(hostname):
        if len(hostname.split(".")) > 4:
            add_finding(
                "excessive_subdomains",
                "medium",
                hostname,
                "Unusually many hostname labels were detected."
            )

            add_check(
                "subdomains",
                "flag",
                "Excessive hostname labels detected."
            )
        else:
            add_check(
                "subdomains",
                "pass",
                "No excessive hostname labels detected."
            )

    # 7. Suspicious characters.
    if re.search(r"[\x00-\x20<>\"{}|\\^`]", url):
        add_finding(
            "suspicious_characters",
            "medium",
            url,
            "Unusual characters were detected in the URL."
        )

        add_check(
            "url_characters",
            "flag",
            "Suspicious characters detected."
        )
    else:
        add_check(
            "url_characters",
            "pass",
            "No suspicious raw characters detected."
        )

    # 8. HTTPS.
    if parsed.scheme.lower() == "http":
        add_finding(
            "insecure_http",
            "low",
            "http://",
            "HTTP does not encrypt the connection. This alone does not prove fraud."
        )

        add_check(
            "https",
            "flag",
            "HTTP connection detected."
        )
    else:
        add_check(
            "https",
            "pass",
            "HTTPS scheme detected; legitimacy is not guaranteed."
        )

    # 9. DNS safety.
    if not is_ip_address(hostname) and not (
        hostname == "localhost" or hostname.endswith(".localhost")
    ):
        dns_result = check_dns_safety(hostname)

        add_check(
            "dns_safety",
            dns_result["status"],
            dns_result["details"]
        )

        if dns_result["status"] == "flag":
            add_finding(
                "unsafe_dns_resolution",
                "critical",
                hostname,
                dns_result["details"]
            )

    else:
        add_check(
            "dns_safety",
            "flag",
            "DNS inspection skipped because the destination is an IP or localhost."
        )

    # 10. Company identity.
    add_check(
        "company_identity",
        "unknown",
        (
            "A trusted official company domain is required for verification."
            if claimed_company
            else "No claimed company was provided."
        )
    )

    # 11. Overall result.
    if any(
        f["severity"] in {"high", "critical"}
        for f in findings
    ):
        overall_status = "flag"
        summary = "Potentially suspicious URL indicators were detected."

    elif findings:
        overall_status = "flag"
        summary = "Some URL indicators require additional verification."

    else:
        overall_status = "unknown"
        summary = (
            "No suspicious structural indicators were detected. "
            "Website legitimacy has not been verified."
        )

    return {
        "status": overall_status,
        "analysis_type": "url",
        "url_domain": hostname,
        "summary": summary,
        "findings": findings,
        "checks": checks,
        "claimed_company": claimed_company,
        "analysis_method": "static_url_and_dns_rules"
    }
