"""Read-only Petlium tools. Only the local process handles the partner key."""

import argparse
import logging
import os
from contextlib import asynccontextmanager
from typing import Annotated, Any, Literal

from dotenv import dotenv_values
from mcp.server.fastmcp import Context, FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from petlium import PROFILE_ENDPOINTS, connect, get
from petlium import get_blood_group as lookup_group


@asynccontextmanager
async def lifespan(_server):
    async with connect() as client:
        yield client


mcp = FastMCP("Petlium", lifespan=lifespan, log_level="WARNING")
read = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True
)
Id = Annotated[str, Field(pattern=r"^[a-z][a-z0-9]{23}$")]
Limit = Annotated[int, Field(ge=1, le=100)]
Kind = Literal["purebred", "variety", "crossbreed", "mixed", "unknown"]


@mcp.tool(annotations=read)
async def list_species(
    ctx: Context,
    q: str | None = None,
    has_breeds: bool | None = None,
    lang: str | None = None,
    cursor: str | None = None,
    limit: Limit = 10,
) -> dict[str, Any]:
    """Search domestic species by name. Reuse next_cursor with unchanged filters for more."""
    return await get(
        ctx.request_context.lifespan_context,
        "species",
        q=q,
        has_breeds=has_breeds,
        lang=lang,
        cursor=cursor,
        limit=limit,
    )


@mcp.tool(annotations=read)
async def get_species(ctx: Context, id: Id, lang: str | None = None) -> dict[str, Any]:
    """Resolve a species ID, including its scientific taxa and breed availability."""
    return await get(ctx.request_context.lifespan_context, f"species/{id}", lang=lang)


@mcp.tool(annotations=read)
async def list_breeds(
    ctx: Context,
    species_id: Id,
    q: str | None = None,
    kind: Kind | None = None,
    lang: str | None = None,
    cursor: str | None = None,
    limit: Limit = 10,
) -> dict[str, Any]:
    """Search breeds for a selected species. Pass next_cursor as cursor for another page."""
    return await get(
        ctx.request_context.lifespan_context,
        f"species/{species_id}/breeds",
        q=q,
        kind=kind,
        lang=lang,
        cursor=cursor,
        limit=limit,
    )


@mcp.tool(annotations=read)
async def get_breed(ctx: Context, id: Id, lang: str | None = None) -> dict[str, Any]:
    """Resolve a breed by ID and verify its species_id."""
    return await get(ctx.request_context.lifespan_context, f"breeds/{id}", lang=lang)


@mcp.tool(annotations=read)
async def list_animal_colors(
    ctx: Context,
    species_id: Id | None = None,
    breed_id: Id | None = None,
    category: Literal["coat", "plumage", "scales", "pattern", "morph"] | None = None,
    strict: bool | None = None,
    lang: str | None = None,
    cursor: str | None = None,
    limit: Limit = 10,
) -> dict[str, Any]:
    """List colors by species or breed. Use strict for breed evidence only.
    Omit IDs for the vocabulary. Check fallback and preserve sources.
    """
    return await get(
        ctx.request_context.lifespan_context,
        "animal-colors",
        species_id=species_id,
        breed_id=breed_id,
        category=category,
        strict=strict,
        lang=lang,
        cursor=cursor,
        limit=limit,
    )


def register_profile(path: str, description: str):
    @mcp.tool(name="list_" + path.replace("-", "_"), description=description, annotations=read)
    async def lookup(
        ctx: Context,
        species_id: Id | None = None,
        breed_id: Id | None = None,
        scope: Literal["species", "breed"] | None = None,
        lang: str | None = None,
        cursor: str | None = None,
        limit: Limit = 10,
    ) -> dict[str, Any]:
        return await get(
            ctx.request_context.lifespan_context,
            path,
            species_id=species_id,
            breed_id=breed_id,
            scope=scope,
            lang=lang,
            cursor=cursor,
            limit=limit,
        )


for path, description in PROFILE_ENDPOINTS.items():
    register_profile(path, description)


@mcp.tool(annotations=read)
async def list_blood_groups(
    ctx: Context,
    species_id: Id,
    classification: Literal["clinical", "research"] | None = None,
    kind: Literal["system", "antigen", "type", "research_observation"] | None = None,
    cursor: str | None = None,
    limit: Limit = 10,
) -> dict[str, Any]:
    """List reference terms by species. Read evidence_status, completeness and note even on empty pages.
    Keep research observations separate. Never infer blood type or transfusion compatibility.
    """
    return await get(
        ctx.request_context.lifespan_context,
        f"species/{species_id}/blood-groups",
        classification=classification,
        kind=kind,
        cursor=cursor,
        limit=limit,
    )


@mcp.tool(annotations=read)
async def get_blood_group(
    ctx: Context,
    species_id: Id,
    group_id: Annotated[str, Field(min_length=1, max_length=128, pattern=r"\S")],
) -> dict[str, Any]:
    """Resolve an exact id or parent_id from list_blood_groups. Returns zero or one entry in data.
    Preserve label case and catalog evidence. Never infer blood type or transfusion compatibility.
    """
    return await lookup_group(
        ctx.request_context.lifespan_context, species_id, group_id
    )


@mcp.tool(annotations=read)
async def list_taxa(
    ctx: Context,
    q: str | None = None,
    rank: str | None = None,
    lang: str | None = None,
    cursor: str | None = None,
    limit: Limit = 10,
) -> dict[str, Any]:
    """Search scientific taxa. Pass next_cursor as cursor for another page."""
    return await get(
        ctx.request_context.lifespan_context,
        "taxa",
        q=q,
        rank=rank,
        lang=lang,
        cursor=cursor,
        limit=limit,
    )


@mcp.tool(annotations=read)
async def get_taxon(ctx: Context, id: Id, lang: str | None = None) -> dict[str, Any]:
    """Resolve a taxon by ID, including parent and synonyms."""
    return await get(ctx.request_context.lifespan_context, f"taxa/{id}", lang=lang)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env-file", help="Private file with Petlium credentials")
    args = parser.parse_args()
    if args.env_file:
        try:
            with open(args.env_file, encoding="utf-8-sig") as stream:
                settings = dotenv_values(stream=stream, interpolate=False)
        except OSError:
            parser.error("Cannot open the Petlium credentials file")
        if not (settings.get("PETLIUM_API_KEY") or "").strip():
            parser.error("Set PETLIUM_API_KEY in the credentials file")
        # Keep each client on its configured account and API origin.
        os.environ["PETLIUM_API_KEY"] = settings["PETLIUM_API_KEY"]
        os.environ.pop("PETLIUM_API_URL", None)
        if settings.get("PETLIUM_API_URL"):
            os.environ["PETLIUM_API_URL"] = settings["PETLIUM_API_URL"]
    logging.getLogger("httpx").setLevel(logging.WARNING)
    mcp.run(transport="stdio")
