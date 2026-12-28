# API client

The web client calls the existing same-origin auth and v1 routes with session
cookies. Redirects and caching are disabled. It never retries a write.
The server validates identity, input, access and state transitions.
Mobile session transport remains outside this package's current implementation.
