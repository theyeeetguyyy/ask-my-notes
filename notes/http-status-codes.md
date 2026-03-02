# HTTP status codes

- **200 OK**: the request worked.
- **201 Created**: a new resource was made, usually after a POST.
- **204 No Content**: success with nothing to return.
- **301 / 302**: permanent / temporary redirect.
- **400 Bad Request**: the client sent something malformed.
- **401 Unauthorized**: missing or invalid credentials.
- **403 Forbidden**: authenticated, but not allowed.
- **404 Not Found**: no such resource.
- **429 Too Many Requests**: you are being rate limited, back off and retry later.
- **500 Internal Server Error**: the server crashed on a valid request.
- **502 / 503 / 504**: bad gateway, service unavailable, gateway timeout. Often temporary, so retry with backoff.

Rule of thumb: 2xx means success, 3xx redirect, 4xx the client's fault, 5xx the server's fault.
