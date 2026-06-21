"""Lightweight SEO scoring by fetching the website HTML. No API key needed."""
import httpx
from src.core.logging import logger


async def check_seo(url: str) -> dict:
    """Fetch website, score 0-100 based on basic SEO indicators. Returns dict of findings."""
    if not url:
        return {"seo_score": 0, "mobile_friendly": False, "has_meta_pixel": False}

    if not url.startswith("http"):
        url = f"https://{url}"

    score = 0
    mobile_friendly = False
    has_meta_pixel = False

    try:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, timeout=10)
            html = r.text.lower()

            # +15: site loads successfully
            if r.status_code == 200:
                score += 15

            # +15: has <title> tag
            if "<title>" in html and "</title>" in html:
                score += 15

            # +15: has meta description
            if 'name="description"' in html or "name='description'" in html:
                score += 15

            # +10: has h1 tag
            if "<h1" in html:
                score += 10

            # +10: has viewport meta (mobile friendly)
            if "viewport" in html:
                score += 10
                mobile_friendly = True

            # +10: uses HTTPS
            if r.url.scheme == "https":
                score += 10

            # +10: has OG tags (social sharing ready)
            if 'property="og:' in html or "property='og:" in html:
                score += 10

            # +5: has structured data
            if "application/ld+json" in html:
                score += 5

            # +5: has canonical URL
            if 'rel="canonical"' in html:
                score += 5

            # Meta pixel check
            if "fbq(" in html or "facebook.com/tr" in html or "meta pixel" in html:
                has_meta_pixel = True

    except Exception as e:
        logger.warning("seo_check_failed", url=url, error=str(e))
        return {"seo_score": 20, "mobile_friendly": False, "has_meta_pixel": False}

    return {"seo_score": min(score, 100), "mobile_friendly": mobile_friendly, "has_meta_pixel": has_meta_pixel}
