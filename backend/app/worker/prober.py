import asyncio
import ssl
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse
from cryptography import x509


@dataclass
class ProbeResult:
    is_healthy: bool
    status_code: int | None
    latency_ms: float
    tls_expires_at: datetime | None
    tls_days_left: int | None
    error_message: str | None = None


async def inspect_tls_endpoint(url: str, timeout_s: float = 5.0) -> ProbeResult:
    parsed = urlparse(url)
    host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    start = time.perf_counter()

    # Use CERT_NONE so we can still inspect expired/self-signed mock certs
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port, ssl=ctx), timeout=timeout_s
        )
        ssl_obj = writer.get_extra_info("ssl_object")
        der_cert = ssl_obj.getpeercert(binary_form=True) if ssl_obj else None
        writer.close()
        await writer.wait_closed()
        latency_ms = round((time.perf_counter() - start) * 1000.0, 2)

        if not der_cert:
            return ProbeResult(False, None, latency_ms, None, None, "no peer certificate")

        cert = x509.load_der_x509_certificate(der_cert)
        expires_at = cert.not_valid_after_utc
        days_left = (expires_at - datetime.now(timezone.utc)).days
        is_ok = days_left > 0
        err = None if is_ok else f"certificate expired ({days_left}d)"
        # TLS-only check: leave HTTP status_code as None
        return ProbeResult(is_ok, None, latency_ms, expires_at, days_left, err)
    except Exception as exc:
        latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
        return ProbeResult(False, None, latency_ms, None, None, str(exc))
