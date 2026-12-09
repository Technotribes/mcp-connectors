# Labels that tell Claude what kind of tool each one is
from mcp_types import ToolAnnotations

# only looks, changes nothing
READ_ONLY = ToolAnnotations(read_only_hint=True)
