"""Controller for users."""

from pynest import Controller, Get


@Controller("/users")
class UsersController:
    """Handle users requests."""

    @Get("/")
    async def find_all(self):
        """Return all users."""
        return {"data": []}
