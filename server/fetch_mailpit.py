"""Fetch Mailpit (the mail sink inside Demo's image) for the platform being built, and check it.

Run by server/Dockerfile: python fetch_mailpit.py <docker TARGETARCH> <folder>
"""

import hashlib
import io
import sys
import tarfile
import urllib.request

VERSION = "1.35.0"
SHA256 = {  # mailpit-linux-<arch>.tar.gz from github.com/axllent/mailpit/releases/tag/v1.35.0
    "amd64": "5e1aa072d22fbd7a171a1cd55ae98ae6b9f237dee90ad9c9779c48e11674f130",
    "arm64": "506ae5fe69ccbc01b6c55fa346b9ee5da5b2c7a88d544619907c9133dcc37f6a",
}

arch, folder = sys.argv[1], sys.argv[2]
url = f"https://github.com/axllent/mailpit/releases/download/v{VERSION}/mailpit-linux-{arch}.tar.gz"
data = urllib.request.urlopen(url, timeout=120).read()
if hashlib.sha256(data).hexdigest() != SHA256[arch]:
    sys.exit(f"Mailpit {VERSION} for {arch} doesn't match its checksum")
with tarfile.open(fileobj=io.BytesIO(data)) as archive:
    archive.extract("mailpit", folder, filter="data")
print(f"Mailpit {VERSION} ({arch}) in {folder}")
