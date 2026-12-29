"""HTTP endpoints for each user's personal book library."""

from pynest import (
    ApiBearerAuth,
    ApiOperation,
    ApiParam,
    ApiQuery,
    ApiResponse,
    ApiTags,
    Controller,
    CurrentUser,
    Delete,
    Get,
    HttpCode,
    Param,
    Patch,
    Post,
    Query,
    UseGuards,
)

from ..auth.jwt_auth_guard import JwtAuthGuard
from .book_dto import (
    BookListResponseDTO,
    BookResponseDTO,
    BookStatsResponseDTO,
    BookStatus,
    CreateBookDTO,
    UpdateBookDTO,
)
from .books_service import BookService


@Controller("/books")
@ApiTags("Books")
@ApiBearerAuth(description="Use the access_token returned by /auth/login.")
@UseGuards(JwtAuthGuard)
class BooksController:
    """Manage books owned by the authenticated user."""

    def __init__(self, book_service: BookService):
        self.book_service = book_service

    @Post("/")
    @HttpCode(201)
    @ApiOperation(
        summary="Add a book",
        description="Adds a book to the authenticated user's library.",
    )
    @ApiResponse(201, description="The new library entry.", model=BookResponseDTO)
    @ApiResponse(401, description="The access token is missing or invalid.")
    @ApiResponse(422, description="The book data is invalid.")
    async def create_book(
        self,
        body: CreateBookDTO,
        current_user=CurrentUser(),
    ):
        return await self.book_service.create(self._user_id(current_user), body)

    @Get("/")
    @ApiOperation(
        summary="List my books",
        description=(
            "Returns only the authenticated user's books. Filter by text or "
            "reading status and use skip/limit for pagination."
        ),
    )
    @ApiQuery("q", description="Match a title, author, or tag.", example="Dune")
    @ApiQuery(
        "status",
        description="Filter by reading status.",
        schema={
            "type": "string",
            "enum": ["want_to_read", "reading", "finished"],
        },
    )
    @ApiQuery("skip", description="Number of matching books to skip.", schema={"type": "integer", "minimum": 0})
    @ApiQuery("limit", description="Maximum results (1 to 100).", schema={"type": "integer", "minimum": 1, "maximum": 100})
    @ApiResponse(200, description="A paginated list of the user's books.", model=BookListResponseDTO)
    @ApiResponse(401, description="The access token is missing or invalid.")
    async def list_books(
        self,
        current_user=CurrentUser(),
        query: str | None = Query("q", None),
        status: BookStatus | None = Query("status", None),
        skip: int = Query("skip", 0),
        limit: int = Query("limit", 20),
    ):
        return await self.book_service.list_for_user(
            self._user_id(current_user),
            skip=skip,
            limit=limit,
            query=query,
            status=status,
        )

    @Get("/stats/summary")
    @ApiOperation(
        summary="Get my library counts",
        description="Counts the user's books by reading status.",
    )
    @ApiResponse(200, description="Book totals grouped by status.", model=BookStatsResponseDTO)
    @ApiResponse(401, description="The access token is missing or invalid.")
    async def get_stats(self, current_user=CurrentUser()):
        return await self.book_service.stats_for_user(self._user_id(current_user))

    @Get("/{book_id}")
    @ApiOperation(
        summary="Get a book",
        description="Returns one book from the authenticated user's library.",
    )
    @ApiParam("book_id", description="MongoDB ObjectId of the library entry.")
    @ApiResponse(200, description="The requested book.", model=BookResponseDTO)
    @ApiResponse(401, description="The access token is missing or invalid.")
    @ApiResponse(404, description="The book does not exist in your library.")
    async def get_book(
        self,
        current_user=CurrentUser(),
        book_id: str = Param("book_id"),
    ):
        return await self.book_service.get_owned(
            self._user_id(current_user),
            book_id,
        )

    @Patch("/{book_id}")
    @ApiOperation(
        summary="Update a book",
        description="Updates selected fields on one of your library entries.",
    )
    @ApiParam("book_id", description="MongoDB ObjectId of the library entry.")
    @ApiResponse(200, description="The updated book.", model=BookResponseDTO)
    @ApiResponse(401, description="The access token is missing or invalid.")
    @ApiResponse(404, description="The book does not exist in your library.")
    @ApiResponse(422, description="The update data is invalid or empty.")
    async def update_book(
        self,
        body: UpdateBookDTO,
        current_user=CurrentUser(),
        book_id: str = Param("book_id"),
    ):
        return await self.book_service.update_owned(
            self._user_id(current_user),
            book_id,
            body,
        )

    @Delete("/{book_id}")
    @HttpCode(204)
    @ApiOperation(
        summary="Remove a book",
        description="Deletes one book from the authenticated user's library.",
    )
    @ApiParam("book_id", description="MongoDB ObjectId of the library entry.")
    @ApiResponse(204, description="The book was deleted.")
    @ApiResponse(401, description="The access token is missing or invalid.")
    @ApiResponse(404, description="The book does not exist in your library.")
    async def delete_book(
        self,
        current_user=CurrentUser(),
        book_id: str = Param("book_id"),
    ):
        await self.book_service.delete_owned(self._user_id(current_user), book_id)

    @staticmethod
    def _user_id(user: dict) -> str:
        return str(user.get("_id", user.get("id", "")))
