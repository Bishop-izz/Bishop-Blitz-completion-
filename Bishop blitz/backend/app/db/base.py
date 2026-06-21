# Import all the models, so that Base has them before being
# imported by Alembic or the database creation script
from app.db.base_class import Base  # noqa
from app.models.user import User  # noqa
from app.models.settings import Settings  # noqa
from app.models.bot import Bot  # noqa
from app.models.game import Game  # noqa
from app.models.move import Move  # noqa
from app.models.analysis import Analysis  # noqa
from app.models.puzzle import Puzzle, PuzzleAttempt  # noqa
from app.models.opening import Opening  # noqa
from app.models.book import Book  # noqa
