import httpx
from django.conf import settings
from django.core.cache import cache

BASE_URL = getattr(settings, 'ART_INSTITUTE_BASE_URL', 'https://api.artic.edu/api/v1')
FIELDS = 'id,title,artist_display,image_id'
IIIF_BASE = 'https://www.artic.edu/iiif/2'


def _artwork_cache_key(artwork_id: int) -> str:
    return f'artwork_{artwork_id}'


def get_artwork(artwork_id: int) -> dict | None:
    cache_key = _artwork_cache_key(artwork_id)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        response = httpx.get(
            f'{BASE_URL}/artworks/{artwork_id}',
            params={'fields': FIELDS},
            timeout=10,
        )
    except httpx.RequestError:
        return None

    if response.status_code != 200:
        return None

    data = response.json().get('data')
    if not data:
        return None

    result = {
        'id': data['id'],
        'title': data.get('title', ''),
        'artist': data.get('artist_display', ''),
        'image_url': _build_image_url(data.get('image_id')),
    }
    cache.set(cache_key, result)
    return result


def _build_image_url(image_id: str | None) -> str:
    if not image_id:
        return ''
    return f'{IIIF_BASE}/{image_id}/full/843,/0/default.jpg'
