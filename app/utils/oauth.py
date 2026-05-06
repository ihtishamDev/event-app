import os
import httpx
from typing import Dict, Optional

GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
FACEBOOK_USERINFO_URL = "https://graph.facebook.com/me"
TWITTER_USERINFO_URL = "https://api.twitter.com/2/users/me"

async def verify_google_token(token: str) -> Optional[Dict]:
    """
    Verify Google OAuth token and return user info
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {token}"},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return {
                    "email": data.get("email"),
                    "full_name": data.get("name"),
                    "provider": "google",
                    "provider_id": data.get("id")
                }
    except Exception as e:
        print(f"Google token verification failed: {e}")
    return None


async def verify_facebook_token(token: str) -> Optional[Dict]:
    """
    Verify Facebook OAuth token and return user info
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                FACEBOOK_USERINFO_URL,
                params={
                    "access_token": token,
                    "fields": "id,email,name"
                },
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return {
                    "email": data.get("email"),
                    "full_name": data.get("name"),
                    "provider": "facebook",
                    "provider_id": data.get("id")
                }
    except Exception as e:
        print(f"Facebook token verification failed: {e}")
    return None


async def verify_twitter_token(token: str) -> Optional[Dict]:
    """
    Verify Twitter OAuth 2.0 token and return user info
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                TWITTER_USERINFO_URL,
                headers={
                    "Authorization": f"Bearer {token}",
                    "User-Agent": "v2UserLookupPython"
                },
                params={"user.fields": "created_at"},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                user = data.get("data", {})
                return {
                    "email": user.get("username") + "@twitter.local",  # Twitter doesn't always provide email
                    "full_name": user.get("name"),
                    "provider": "twitter",
                    "provider_id": user.get("id")
                }
    except Exception as e:
        print(f"Twitter token verification failed: {e}")
    return None
