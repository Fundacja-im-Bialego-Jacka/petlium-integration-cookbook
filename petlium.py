"""Small async client shared by the examples and stdio server."""

import os
import re
from contextlib import asynccontextmanager

import httpx

API = "https://api.petlium.dev"


PROFILE_ENDPOINTS = {
    "animal-measurements": "Observed weight in kg and dimensions in cm. Keep means and medians separate.",
    "animal-sizes": "Dog weight bands and breed sizes. The upper weight bound is exclusive.",
    "life-expectancy": "Life expectancy at birth by population and sex with 95% confidence intervals.",
    "life-stages": "Age bands in completed months. For a breed, request its parent species definitions.",
    "coat-types": "Observed coat length, texture and undercoat. Check the variety studied.",
    "eye-colors": "Observed iris colors. Check population restrictions before displaying a breed option.",
    "distinctive-features": "Breed traits and individual identification terms. Use scope to distinguish them.",
}


class PetliumError(Exception):
    pass


@asynccontextmanager
async def connect(*, require_key: bool = True):
    key = os.getenv("PETLIUM_API_KEY", "").strip()
    if (require_key and not key) or not key.isascii() or not key.isprintable():
        raise PetliumError("Set PETLIUM_API_KEY in the server environment.")
    base = os.getenv("PETLIUM_API_URL", API).rstrip("/")
    if base != API and not re.fullmatch(
        r"http://(localhost|127\.0\.0\.1):[0-9]{1,5}", base
    ):
        raise PetliumError("Use the production API or a loopback development port.")
    async with httpx.AsyncClient(
        base_url=base + "/v1/",
        headers={"Authorization": f"Bearer {key}"} if key else {},
        timeout=10,
        trust_env=False,
        follow_redirects=False,
    ) as client:
        yield client


async def get(client: httpx.AsyncClient, path: str, **filters):
    try:
        response = await client.get(
            path, params={k: v for k, v in filters.items() if v is not None}
        )
    except httpx.RequestError:
        raise PetliumError("Petlium unavailable. Retry later.") from None
    if response.status_code != 200:
        hint = {
            400: "Check filters and cursor.",
            401: "Check PETLIUM_API_KEY.",
            403: "Access denied.",
            404: "Record not found.",
            429: "Rate limited. Wait before retrying.",
        }.get(response.status_code, "Request failed.")
        trace = response.headers.get("x-trace-id", "")
        suffix = f" Trace {trace}" if re.fullmatch("[a-f0-9]{32}", trace) else ""
        raise PetliumError(f"Petlium HTTP {response.status_code}. {hint}{suffix}")
    try:
        result = response.json()
        if isinstance(result, dict):
            return result
    except ValueError:
        pass
    raise PetliumError("Unexpected Petlium response.")


async def get_blood_group(client: httpx.AsyncClient, species_id: str, group_id: str):
    result = await get(
        client,
        f"species/{species_id}/blood-groups",
        group_id=group_id,
    )
    # Older API releases ignore unknown query parameters.
    entries = result.get("data")
    if not isinstance(entries, list):
        raise PetliumError("Expected a blood group catalog.")
    if len(entries) > 1 or (entries and entries[0].get("id") != group_id):
        raise PetliumError("The API did not apply the group_id filter.")
    return result
