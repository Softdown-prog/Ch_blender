"""Local stdio-only MCP server. No render, network client, filesystem write or shell tools."""
import sys
sys.dont_write_bytecode = True

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from mcp_api import (compact, profile_info, material_list, material_info, color_info,
                     recipe_info, request_info, sprite_info)

mcp = FastMCP("CH Blender", instructions="Read-only CH Blender V1. Discover profiles first. "
              "Terrania recipes and sprites remain candidates; no tool executes or promotes them.")
READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                            idempotentHint=True, openWorldHint=False)


def response(fn,*args):
    try:
        return compact(fn(*args))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
        raise ToolError(compact({"contract":"CH_MCP_ERROR_V1","status":"error",
                                 "code":"CH_MCP_INPUT_INVALID","message":str(exc)[:180]})) from None


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def ch_capabilities(profile: str | None = None) -> str:
    """Discover one profile or the compact list; declared capabilities, not live runner status."""
    return response(profile_info,profile)


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def ch_list_materials(kind: str | None = None) -> str:
    """List Terrania material IDs, kinds and reference status; optional kind filter."""
    return response(material_list,kind)


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def ch_describe_material(material_id: str) -> str:
    """Read one canonical material by ID, with exact source and unlit input swatch."""
    return response(material_info,material_id)


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def ch_linearize_color(hex_srgb: str) -> str:
    """Convert #RRGGBB to scene-linear RGB, not inverse AgX."""
    return response(color_info,hex_srgb)


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def ch_validate_recipe(asset_id: str) -> str:
    """Check a tracked Terrania handoff recipe and matching model by asset ID. No Blender."""
    return response(recipe_info,asset_id)


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def ch_validate_bake_request(job_id: str) -> str:
    """Validate one tracked canonical Terrania bake request by ID. Does not queue a job."""
    return response(request_info,job_id)


@mcp.tool(annotations=READ_ONLY, structured_output=False)
def ch_audit_sprite(job_id: str, expected_sha256: str) -> str:
    """Audit an operator-imported PNG at out/ch_blender_mcp/<job-id>/<asset>.png. Requires trusted SHA256; review only."""
    return response(sprite_info,job_id,expected_sha256)


if __name__ == "__main__":
    mcp.run(transport="stdio")
