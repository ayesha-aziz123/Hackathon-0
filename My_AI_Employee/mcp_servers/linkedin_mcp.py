"""
LinkedIn MCP Server - FastMCP server for publishing LinkedIn posts and managing connections
Phase 1: Silver Tier Implementation (Mock Responses)
TODO: Full LinkedIn API integration in Gold tier
"""
import os
from datetime import datetime
from typing import Optional
from fastmcp import FastMCP
from pydantic import BaseModel, Field, field_validator
from .common.sanitizer import sanitize_api_request, sanitize_api_response
from pydantic.functional_validators import field_validator


class LinkedInPostRequest(BaseModel):
    """Request model for publishing LinkedIn posts"""
    text: str = Field(..., description="The main text content of the post")
    visibility: Optional[str] = Field(default="PUBLIC", description="Who can see the post")
    hashtags: Optional[list[str]] = Field(default=[], description="Hashtags to include in the post")
    image_urls: Optional[list[str]] = Field(default=[], description="URLs of images to include in the post")
    dry_run: bool = Field(default=False, description="Whether to simulate publishing without actually publishing")

    @field_validator('visibility')
    @classmethod
    def validate_visibility(cls, v):
        """Validate visibility options"""
        if v and v not in ["PUBLIC", "CONNECTIONS_ONLY"]:
            raise ValueError(f'Invalid visibility: {v}. Must be PUBLIC or CONNECTIONS_ONLY')
        return v


class LinkedInPostResponse(BaseModel):
    """Response model for LinkedIn post publishing"""
    success: bool
    post_id: Optional[str] = None
    url: Optional[str] = None
    timestamp: str
    engagement_metrics: Optional[dict] = None
    error_message: Optional[str] = None


class ConnectionRequest(BaseModel):
    """Request model for sending LinkedIn connection requests"""
    profile_url: str = Field(..., description="LinkedIn profile URL to connect with")
    message: Optional[str] = Field(default=None, description="Personalized message to include with the request")
    dry_run: bool = Field(default=False, description="Whether to simulate sending without actually sending")


class LinkedInResponse(BaseModel):
    """Response model for LinkedIn actions"""
    success: bool
    timestamp: str
    error_message: Optional[str] = None


class Error(BaseModel):
    """Error response model"""
    error: str
    message: str


app = FastMCP(
    name="LinkedIn MCP Server",
    instructions="FastMCP server for publishing LinkedIn posts and managing connections (Silver Tier Mock Implementation)",
    version="1.0.0"
)


async def publish_post_impl(request: LinkedInPostRequest) -> LinkedInPostResponse:
    """
    Publish a post to LinkedIn (Phase 1: Mock Implementation for Silver Tier)
    
    This function currently returns mock success responses. Full LinkedIn API integration
    will be implemented in the Gold tier.
    
    Args:
        request: LinkedInPostRequest containing post content and options
        
    Returns:
        LinkedInPostResponse with mock success data
    """
    try:
        # Sanitize the request for logging
        sanitized_request = sanitize_api_request(request.model_dump())

        print(f"Processing LinkedIn post request: {sanitized_request['text'][:50]}...")

        if request.dry_run:
            print("[DRY RUN] Would publish LinkedIn post")
            return LinkedInPostResponse(
                success=True,
                post_id=f"dry_run_{int(datetime.now().timestamp())}",
                url="https://linkedin.com/dry-run-post",
                timestamp=datetime.now().isoformat(),
                engagement_metrics={"likes": 0, "comments": 0}
            )

        # TODO: Full LinkedIn API integration in Gold tier
        # For Silver tier, return mock success response
        post_id = f"mock_post_{int(datetime.now().timestamp())}"
        post_url = f"https://linkedin.com/posts/{post_id}"
        
        print(f"LinkedIn post published successfully with ID: {post_id} (MOCK RESPONSE - Gold tier implementation coming)")

        return LinkedInPostResponse(
            success=True,
            post_id=post_id,
            url=post_url,
            timestamp=datetime.now().isoformat(),
            engagement_metrics={"likes": 0, "comments": 0}
        )

    except ValueError as ve:
        # Handle validation errors
        error_msg = f"Validation error in publish_post: {str(ve)}"
        print(error_msg)
        return LinkedInPostResponse(
            success=False,
            timestamp=datetime.now().isoformat(),
            error_message=error_msg
        )
    except Exception as e:
        # Handle unexpected errors
        error_msg = f"Unexpected error in publish_post: {str(e)}"
        print(error_msg)
        return LinkedInPostResponse(
            success=False,
            timestamp=datetime.now().isoformat(),
            error_message=error_msg
        )


@app.tool(
    name="publish_post",
    description="Publish a post to LinkedIn (Silver Tier Mock Implementation)"
)
async def publish_post(request: LinkedInPostRequest) -> LinkedInPostResponse:
    """
    Wrapper function for the FastMCP tool registration
    """
    return await publish_post_impl(request)


async def send_connection_request_impl(request: ConnectionRequest) -> LinkedInResponse:
    """
    Send a LinkedIn connection request (Phase 1: Mock Implementation for Silver Tier)
    
    This function currently returns mock success responses. Full LinkedIn API integration
    will be implemented in the Gold tier.
    
    Args:
        request: ConnectionRequest containing profile URL and optional message
        
    Returns:
        LinkedInResponse with mock success data
    """
    try:
        # Sanitize the request for logging
        sanitized_request = sanitize_api_request(request.model_dump())

        print(f"Processing LinkedIn connection request: {sanitized_request['profile_url']}")

        if request.dry_run:
            print(f"[DRY RUN] Would send connection request to: {request.profile_url}")
            return LinkedInResponse(
                success=True,
                timestamp=datetime.now().isoformat()
            )

        # TODO: Full LinkedIn API integration in Gold tier
        # For Silver tier, return mock success response
        print(f"Connection request sent to: {request.profile_url} (MOCK RESPONSE - Gold tier implementation coming)")

        return LinkedInResponse(
            success=True,
            timestamp=datetime.now().isoformat()
        )

    except Exception as e:
        # Handle unexpected errors
        error_msg = f"Unexpected error in send_connection_request: {str(e)}"
        print(error_msg)
        return LinkedInResponse(
            success=False,
            timestamp=datetime.now().isoformat(),
            error_message=error_msg
        )


@app.tool(
    name="send_connection_request",
    description="Send a LinkedIn connection request (Silver Tier Mock Implementation)"
)
async def send_connection_request(request: ConnectionRequest) -> LinkedInResponse:
    """
    Wrapper function for the FastMCP tool registration
    """
    return await send_connection_request_impl(request)


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv('LINKEDIN_MCP_PORT', '8001'))
    print(f"Starting LinkedIn MCP Server on port {port}")

    uvicorn.run(
        "mcp_servers.linkedin_mcp:app",
        host="0.0.0.0",
        port=port,
        reload=False
    )