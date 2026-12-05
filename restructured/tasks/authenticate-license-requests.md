---
title: Authenticate license requests
content_type: task
summary: Add credentials to license requests with a header config or a request filter, use an async filter to fetch a token first, and refresh the token in the filter when a retry follows a 401.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [license-server-auth.md, drm-config.md]
config_keys: [drm.advanced.headers]
error_codes: [6007]
key_systems: [widevine]
symptoms:
  - license server returns 401 Unauthorized
  - need to send a bearer token or auth header with license requests
  - auth token expires during playback
  - cookie auth fails even though the cookie is set
related: [set-license-server-urls.md, drm-errors.md]
---

# Authenticate license requests

Add credentials to license requests with a header config or a request filter, use an async filter to fetch a token first, and refresh the token in the filter when a retry follows a 401.

If the license server needs credentials, add them to each license request. Without them, the request fails with `LICENSE_REQUEST_FAILED` (error 6007) and HTTP status `401 (Unauthorized)`, and playback hangs when it reaches the encrypted part of the stream.

The examples use a Widevine test proxy, so follow along in Chrome on `localhost` or `https`.

## Add an auth header with config

Set `headers` under `drm.advanced` for the key system. Do this before you call `player.load()`.

```js
player.configure({
  drm: {
    servers: {
      'com.widevine.alpha': 'https://cwip-shaka-proxy.appspot.com/header_auth'
    },
    advanced: {
      'com.widevine.alpha': {
        'headers': {
          // The header name and value the server expects:
          'CWIP-Auth-Header': 'VGhpc0lzQVRlc3QK',
          'customHeader1': 'value1'
        }
      }
    }
  }
});
```

## Add an auth header with a request filter

A request filter can add any header to any request. Register it before you call `player.load()`. Check the request type so only license requests get the header.

```js
player.getNetworkingEngine().registerRequestFilter((type, request, context) => {
  // Only add headers to license requests:
  if (type == shaka.net.NetworkingEngine.RequestType.LICENSE) {
    request.headers['CWIP-Auth-Header'] = 'VGhpc0lzQVRlc3QK';
  }
});
```

Your app can work out the header value before or during the callback.

## Add an auth parameter to the URL

Use a request filter to append the parameter. Requests can carry several URIs for fallback, so `request.uris` is an array.

```js
player.getNetworkingEngine().registerRequestFilter((type, request, context) => {
  if (type == shaka.net.NetworkingEngine.RequestType.LICENSE) {
    request.uris[0] += '?CWIP-Auth-Param=VGhpc0lzQVRlc3QK';
  }
});
```

## Send cookies cross-origin

Set `request.allowCrossSiteCredentials = true` in a request filter. The browser treats cookies as credentials and won't send them cross-origin unless the app [asks for it](https://developer.mozilla.org/en-US/docs/Web/HTTP/Access_control_CORS#Requests_with_credentials) and the server [allows it](https://developer.mozilla.org/en-US/docs/Web/HTTP/Access_control_CORS#Access-Control-Allow-Credentials). Setting the cookie alone still gives you error 6007.

```js
player.getNetworkingEngine().registerRequestFilter((type, request, context) => {
  if (type == shaka.net.NetworkingEngine.RequestType.LICENSE) {
    request.allowCrossSiteCredentials = true;
  }
});
```

The JavaScript app can't set the cookie. The server sets it. In the tutorial, you get it from the proxy's [set_cookie](http://cwip-shaka-proxy.appspot.com/set_cookie) page and confirm it with `document.cookie`.

Don't turn this flag on for every server. If a server doesn't explicitly allow credentials, the request fails even when there are no cookies to send. The console shows a message like this:

```html
Credentials flag is 'true', but the 'Access-Control-Allow-Credentials' header
is ''. It must be 'true' to allow credentials. Origin 'http://localhost' is
therefore not allowed access.
```

## Fetch a token before the license request

Return a Promise from the request filter. The player pauses the license request, your filter fetches a token, and the license request continues with the token attached. Async filters work in v2.1.0 and later. Response filters can be async too.

```js
const licenseServer = 'https://cwip-shaka-proxy.appspot.com/header_auth';
const authTokenServer = 'https://cwip-shaka-proxy.appspot.com/get_auth_token';
let authToken = null;

player.getNetworkingEngine().registerRequestFilter((type, request, context) => {
  if (type != shaka.net.NetworkingEngine.RequestType.LICENSE) return;

  // If we already have the token, attach it right away:
  if (authToken) {
    console.log('Have auth token, attaching to license request.');
    request.headers['CWIP-Auth-Header'] = authToken;
    return;
  }

  // Fetch the token, then attach it:
  console.log('Need auth token.');
  const authRequest = {
    uris: [authTokenServer],
    method: 'POST',
  };
  const requestType = shaka.net.NetworkingEngine.RequestType.APP;
  return player.getNetworkingEngine().request(requestType, authRequest)
      .promise.then((response) => {
        authToken = shaka.util.StringUtils.fromUTF8(response.data);
        console.log('Received auth token', authToken);
        request.headers['CWIP-Auth-Header'] = authToken;
        console.log('License request can now continue.');
      });
});
```

Reload the page. The license request waits while the filter fetches the token, then continues. The console shows `Need auth token.`, then `Received auth token VGhpc0lzQVRlc3QK`, then `License request can now continue.`

## Refresh an expired token after a 401

In v5.0 and later, the player calls the request filter on every retry attempt. Listen for the `retry` event, flag a 401 on a license request, and fetch new credentials in the filter when `request.attempt` is above zero.

```js
let authToken = await getAuthToken(); // Token from an external service
let lastLicenseRequestFailed = false;

player.getNetworkingEngine().addEventListener('retry', (event) => {
  const code = event.error.code;
  const data = event.error.data;

  if (code === shaka.util.Error.Code.BAD_HTTP_STATUS) {
    if (
      Array.isArray(data) &&
      data[1] === 401 && // HTTP Unauthorized
      data[4] === shaka.net.NetworkingEngine.RequestType.LICENSE
    ) {
      lastLicenseRequestFailed = true;
    }
  }
});

player.getNetworkingEngine().registerRequestFilter(async (type, request, context) => {
  if (type == shaka.net.NetworkingEngine.RequestType.LICENSE) {
    if (lastLicenseRequestFailed && request.attempt > 0) {
      authToken = await getAuthToken(); // Fetch new credentials
    }
    lastLicenseRequestFailed = false;
    request.headers['CWIP-Auth-Header'] = authToken;
  }
});
```
