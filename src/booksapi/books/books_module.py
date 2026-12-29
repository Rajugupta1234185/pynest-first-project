"""Books library feature module."""

from pynest import Module, Provider

from ..auth.auth_module import AuthModule
from ..database.database_module import DatabaseModule, mongodb_client_token
from .books_controller import BooksController
from .books_repository import BookRepository
from .books_service import BookService


@Module(
    imports=(AuthModule, DatabaseModule),
    providers=(
        Provider(
            provide=BookRepository,
            use_factory=lambda client: BookRepository(client),
            inject=(mongodb_client_token,),
        ),
        BookService,
    ),
    controllers=(BooksController,),
    exports=(BookService,),
)
class BooksModule:
    """Store and query per-user book libraries."""
