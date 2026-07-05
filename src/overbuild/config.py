import os

# Optional GitHub token: unauthenticated search works but rate-limits hard.
GITHUB_TOKEN = os.getenv("OVERBUILD_GITHUB_TOKEN", "").strip()

# In-process result cache TTL (seconds).
CACHE_TTL_SECONDS = int(os.getenv("OVERBUILD_CACHE_TTL", "3600"))
