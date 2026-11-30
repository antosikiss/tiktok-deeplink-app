from flask import Flask, request, render_template_string
import os

app = Flask(__name__)

# TikTok in-app browser detection patterns (case-insensitive)
TIKTOK_UA_PATTERNS = [
    'tiktok', 'musical_ly', 'bytelocale', 'ttwebview',
    'bytedancewebview', 'jssdk', 'cronet'
]

INSTRUCTIONAL_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Continue to profile</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #ffffff;
            margin: 0;
            padding: 0;
            color: #000;
            text-align: center;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            overflow-x: hidden;
        }
        .top-circle {
            position: absolute;
            top: -8px;
            right: 2px;
            width: 72px;
            height: 72px;
            background: #ff69b4;
            border-radius: 50%;
            z-index: 10;
            box-shadow: 0 1px 6px rgba(0,0,0,0.18);
            animation: pulse-circle 2.8s ease-in-out infinite;
        }
        @keyframes pulse-circle {
            0%, 100% { transform: scale(1); opacity: 0.94; }
            50%      { transform: scale(1.09); opacity: 1; }
        }
        .arrow-wrapper {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 11;
            animation: subtle-nudge 2.4s ease-in-out infinite alternate;
        }
        @keyframes subtle-nudge {
            0%   { transform: translate(0, 0) scale(1); }
            100% { transform: translate(5px, -5px) scale(1.05); }
        }
        .arrow {
            font-size: 44px;
            color: #000000;
            font-weight: bold;
            line-height: 1;
            transform: rotate(-69deg);
        }
        .content {
            position: relative;
            z-index: 3;
            padding: 96px 24px 40px;
            flex: 1;
        }
        h1 {
            font-size: 26px;
            font-weight: 700;
            margin: 0 0 30px;
            line-height: 1.32;
        }
        .steps {
            max-width: 380px;
            margin: 0 auto;
        }
        .step {
            display: flex;
            align-items: center;
            background: #fff0f5;
            border-radius: 999px;
            padding: 16px 20px;
            margin-bottom: 16px;
            text-align: left;
            font-size: 17px;
            font-weight: 600;
            box-shadow: 0 1px 6px rgba(0,0,0,0.07);
        }
        .step-icon {
            width: 48px;
            height: 48px;
            background: #ff69b4;
            color: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 30px;
            margin-right: 16px;
            flex-shrink: 0;
        }
        .footer {
            padding: 20px 0 40px;
            color: #777;
            font-size: 13px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
        }
        .footer-logo {
            width: 18px;
            height: 18px;
            background: #6b46c1;
            color: white;
            font-size: 11px;
            font-weight: bold;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 4px;
        }
    </style>
</head>
<body>
    <div class="top-circle">
        <div class="arrow-wrapper">
            <div class="arrow">→</div>
        </div>
    </div>

    <div class="content">
        <h1>To access the link,<br>follow these 2 simple<br>steps:</h1>

        <div class="steps">
            <div class="step">
                <div class="step-icon">👆</div>
                Click the ... menu in the top right
            </div>
            <div class="step">
                <div class="step-icon">↗️</div>
                Select "Open in browser"
            </div>
        </div>
    </div>

    <div class="footer">
        <div class="footer-logo">□</div>
        Powered by GetAllMyLinks
    </div>
</body>
</html>
"""

# ---- Meta Pixel page (every visitor outside TikTok's in-app browser) ----
FINAL_URL = os.environ.get('FANVUE_URL', 'https://www.fanvue.com/fiona.morgan')
PIXEL_ID  = os.environ.get('META_PIXEL_ID', '1788190642283754')   # Fiona - ffionamorgan.com
PAGE_NAME = os.environ.get('LANDER_NAME', 'Fiona')
TAGLINE   = os.environ.get('LANDER_TAGLINE', 'Come say hi')
BUTTON    = os.environ.get('LANDER_BUTTON', 'See my page')
PHOTO_URL = os.environ.get('LANDER_PHOTO_URL', '')              # optional, e.g. /static/photo.jpg

LANDER_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ name }}</title>
<script>
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,
document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '{{ pixel_id }}');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none"
src="https://www.facebook.com/tr?id={{ pixel_id }}&ev=PageView&noscript=1"></noscript>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, system-ui, sans-serif; background: #111; color: #fff;
         min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 24px; }
  .card { width: 100%; max-width: 380px; text-align: center; }
  img { width: 140px; height: 140px; border-radius: 50%; object-fit: cover; margin-bottom: 16px; }
  h1 { font-size: 22px; margin-bottom: 8px; }
  p { color: #bbb; font-size: 15px; margin-bottom: 24px; }
  a.btn { display: block; background: #ff69b4; color: #fff; text-decoration: none;
          font-weight: 600; font-size: 17px; padding: 16px; border-radius: 12px; }
</style>
</head>
<body>
  <div class="card">
    {% if photo_url %}<img src="{{ photo_url }}" alt="{{ name }}">{% endif %}
    <h1>{{ name }}</h1>
    <p>{{ tagline }}</p>
    <a class="btn" id="go" href="{{ final_url }}">{{ button }}</a>
  </div>
<script>
  // Contact fires once per visitor on the tap; then the link opens.
  // Inside Instagram/Facebook we hand the link to the phone's real browser,
  // because in-app browsers often break sign-up and payment.
  var URL_ = {{ final_url|tojson }};
  var ua = navigator.userAgent || '';
  var isAndroid = /android/i.test(ua);
  var isIOS = /iphone|ipad|ipod/i.test(ua);
  var inApp = /Instagram|FBAN|FBAV|FB_IAB/i.test(ua);

  function openLink() {
    if (inApp && isAndroid) {
      window.location.href = 'intent://' + URL_.split('://')[1] +
        '#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=' +
        encodeURIComponent(URL_) + ';end';
      return;
    }
    if (inApp && isIOS) {
      window.location.href = 'x-safari-' + URL_;          // iOS 17+
      setTimeout(function () {
        if (!document.hidden) { window.location.href = URL_; }
      }, 1200);
      return;
    }
    window.location.href = URL_;
  }

  var tapped = false;
  document.getElementById('go').addEventListener('click', function (e) {
    e.preventDefault();
    if (!tapped && window.fbq) { fbq('track', 'Contact'); }
    tapped = true;
    setTimeout(openLink, 400);
  });
</script>
</body>
</html>
"""


def render_lander():
    return render_template_string(
        LANDER_HTML,
        pixel_id=PIXEL_ID, name=PAGE_NAME, tagline=TAGLINE, button=BUTTON,
        photo_url=PHOTO_URL, final_url=FINAL_URL,
    )


def is_tiktok_inapp(user_agent):
    if not user_agent:
        return False
    ua_lower = user_agent.lower()
    return any(pattern in ua_lower for pattern in TIKTOK_UA_PATTERNS)


# Root route - this is what people hit when they visit www.ffionamorgan.com directly
@app.route('/')
def root():
    user_agent = request.headers.get('User-Agent')
    if is_tiktok_inapp(user_agent):
        return INSTRUCTIONAL_HTML
    else:
        return render_lander()


# Keep the dynamic route in case you ever use other usernames
@app.route('/<username>')
def handle_request(username):
    user_agent = request.headers.get('User-Agent')
    if is_tiktok_inapp(user_agent):
        return INSTRUCTIONAL_HTML
    else:
        return render_lander()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
